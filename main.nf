nextflow.enable.dsl=2

process GENERATE_MANIFEST {
    publishDir "data", mode: 'copy'

    conda '/gpfs/fs7/aafc/projects/J-003407_aba_drought_tolerance/code/conda/envs/stomata_env_step1'

    output:
    path "image_manifest.csv"

    script:
    """
    python ${baseDir}/scripts/generate_manifest.py \
        ${params.images_dir} \
        image_manifest.csv \
        ${params.max_images}
    """
}

process YOLO_DETECT {
    publishDir "${params.outdir}/Step1_Detections", mode: 'copy', pattern: "yolo_output/**"

    conda '/gpfs/fs7/aafc/projects/J-003407_aba_drought_tolerance/code/conda/envs/stomata_env_step1'

    input:
    tuple path(img), path(model)
    path yolo_detect_path // path for the yolo detect.py
    path script_file // the Step1_Wheat_Stomata_Detection.py file

    output:
    // We capture the image and the label file as a tuple
    tuple path("yolo_output/run/${img.baseName}.jpg"),
      path("yolo_output/run/labels/${img.baseName}.txt"),
      emit: yolo_output

    // log which files were skipped because yolo did not detect anything
    path "status_${img.baseName}.csv", emit: status

    script:
    """
    # Force YOLO to save to the current directory (.) 
    # and use 'labels' subfolder for txt
    python $script_file $img $yolo_detect_path $model
    # WORKAROUND: If YOLO found nothing, it won't create the .txt file.
    # We create an empty one so Nextflow doesn't crash.
    mkdir -p yolo_output/run/labels
    if [ ! -f "yolo_output/run/labels/${img.baseName}.txt" ]; then
        touch "yolo_output/run/labels/${img.baseName}.txt"
        echo "${img.baseName},Step 1: No YOLO Detections" > status_${img.baseName}.csv
    else
        echo "${img.baseName},Success" > status_${img.baseName}.csv
    fi
    """
}

process EXTRACT_PATCHES {
    // publishDir "${params.outdir}/Step2_Patches", mode: 'copy'

    conda '/gpfs/fs7/aafc/projects/J-003407_aba_drought_tolerance/code/conda/envs/stomata_env_step2'

    input:
    tuple path(img), path(label)
    path script_file // the Step2_BoundingBox_Extraction.py file
    path incoming_status // We pass the status from Step 1

    output:
    path "boundingBoxes/*", emit: patches
    path "final_status_${task.index}_${img.baseName}.csv", emit: status

    script:
    """
    # Ensure the directory exists in the current work folder
    mkdir -p boundingBoxes
    
    # Run the script with the image and label paths
    # It reads $img and $label and saves to ./boundingBoxes/

    # WORKAROUND: If no patches were created (empty label file), 
    # create a hidden dummy file so Nextflow doesn't crash.
    # and determine final status
    # Logic: If Step 1 already failed, don't even run the python script
    if grep -q "Step 1" $incoming_status; then
        cp $incoming_status final_status_${task.index}_${img.baseName}.csv
        touch "boundingBoxes/${img.baseName}.empty"
    else
        # Run the extraction script
        python $script_file $img $label

        # Check if Step 2 produced nothing
        if [ -z "\$(ls -A boundingBoxes)" ]; then
            touch "boundingBoxes/${img.baseName}.empty"
            echo "${img.baseName},Step 2: No Patches Created" > final_status_${task.index}_${img.baseName}.csv
        else
            echo "${img.baseName},Success" > final_status_${task.index}_${img.baseName}.csv
        fi
    fi
    # FIX: Use the image baseName to ensure the dummy file name is unique

    """
}

process ANALYSIS {

    cpus 2
    memory '16 GB'
    // Increase time slightly since one job now handles 50 images
    time '4h'

    errorStrategy 'retry'
    // Dynamic memory: if it fails, try again with even more RAM
    maxRetries 2
    memory = { 16.GB * task.attempt }

    // publishDir "${params.outdir}/Step3_Measurements", mode: 'copy'
    publishDir "${params.outdir}/Step3_Measurements", mode: 'copy', saveAs: { filename ->
        filename.endsWith('.csv') ? null : filename
    }

    conda '/gpfs/fs7/aafc/projects/J-003407_aba_drought_tolerance/code/conda/envs/stomata_env_step3'

    input:
    path patch_images // List of 50 images
    path static_model // the .pth file
    path script_file // the Step3_Wheat_Measurement.py file

    output:
    path "*.png", emit: out_imgs  // Captures all 50 output images
    path "res_*.csv", emit: out_csv // Captures the batch CSV

    script:
    """
    # Use * to pass all patches in the current directory to the script
    python $script_file --patches $patch_images --model $static_model --outdir . --batch_size 4
    """
}

process MERGE_CSVS {

    publishDir "${params.outdir}/", mode: 'copy'

    conda '/gpfs/fs7/aafc/projects/J-003407_aba_drought_tolerance/code/conda/envs/stomata_env_step3'

    input:
    path csv_files

    output:
    path "res.csv"

    script:
    """
    python - <<'PY'
    import pandas as pd
    from pathlib import Path

    all_csvs = sorted(Path('.').glob('res_*.csv'))
    if not all_csvs:
        raise SystemExit("No CSV files found to merge.")

    df = pd.concat([pd.read_csv(f) for f in all_csvs], ignore_index=True)
    df.to_csv("res.csv", index=False)
    PY
    """
}

process GENERATE_SKIP_REPORT {
    publishDir "${params.outdir}", mode: 'copy'
    
    input:
    path status_files

    output:
    path "pipeline_execution_file_status_log.csv"

    script:
    """
    echo "filename,status" > pipeline_execution_file_status_log.csv
    cat $status_files >> pipeline_execution_file_status_log.csv
    """
}

process COUNT_STOMATA {
    publishDir "${params.outdir}", mode: 'copy'

    conda '/gpfs/fs7/aafc/projects/J-003407_aba_drought_tolerance/code/conda/envs/stomata_env_step1'

    input:
    path merged_csv //res.csv

    output:
    path "stomata_counts.csv"

    script:
    """
    python ${baseDir}/scripts/count_stomata.py \
        $merged_csv \
        stomata_counts.csv
    """
}

workflow {
    manifest_file = GENERATE_MANIFEST()

    manifest = manifest_file
        .splitCsv(header: true)

    // Attach full image paths
    images = manifest.map { row ->
        tuple(file(row.image), row.magnification)
    }

    // Attach model weights
    img_with_model = images.map { img_path, mag ->
        def weights = file("${params.model_folder}/${params.model_map[mag]}")
        tuple(img_path, weights)
    }
    // -----------------------------
    // Scripts
    // -----------------------------
    yolo_detect = file("${params.yolo_folder}/detect.py")
    step3_model = file("${params.model_folder}/Wheat_measurement.pth")
    detect_script = file("${baseDir}/bin/Step1_Wheat_Stomata_Detection.py")
    extract_script = file("${baseDir}/bin/Step2_BoundingBox_Extraction.py")
    measure_script = file("${baseDir}/bin/Step3_Wheat_Measurement.py")

    // Step 1: Detect
    YOLO_DETECT(img_with_model, yolo_detect, detect_script)
    
    // Step 2: Crop (using the output from Step 1)
    EXTRACT_PATCHES(
        YOLO_DETECT.out.yolo_output, 
        extract_script,
        YOLO_DETECT.out.status //Passes the status from Step 1 into Step 2
    )

    // Generate the status report for ALL files
    GENERATE_SKIP_REPORT(EXTRACT_PATCHES.out.status.collect())

    // Step 3: Analyze (using the output from Step 2)
    if( params.run_step3 ) {
        // Group 50 patches together into one "batch" task
        patches_batched = EXTRACT_PATCHES.out.patches.flatten().collate(50)

        ANALYSIS(patches_batched, step3_model, measure_script)

        // ANALYSIS(EXTRACT_PATCHES.out.patches.flatten(), step3_model, measure_script)  // Pass channel of individual images

        merged_csv = ANALYSIS.out.out_csv.collect()
        MERGE_CSVS(merged_csv)

        // Pass the output of MERGE_CSVS into COUNT_STOMATA
        COUNT_STOMATA(MERGE_CSVS.out)
    }
}