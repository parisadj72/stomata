# the following code checks how many classes the model use for detecting stomata was used...
from detectron2.modeling import build_model
from detectron2.checkpoint import DetectionCheckpointer
from detectron2.config import get_cfg
from detectron2 import model_zoo

cfg = get_cfg()
cfg.merge_from_file(model_zoo.get_config_file("COCO-InstanceSegmentation/mask_rcnn_R_50_FPN_3x.yaml"))
cfg.MODEL.WEIGHTS = "models/Wheat_measurement.pth"
cfg.MODEL.ROI_HEADS.NUM_CLASSES = 1  # temporary placeholder
cfg.MODEL.DEVICE = "cpu" 

model = build_model(cfg)
DetectionCheckpointer(model).load(cfg.MODEL.WEIGHTS)

cls_layer = model.roi_heads.box_predictor.cls_score
print("Classifier outputs:", cls_layer.out_features)
print("Foreground classes:", cls_layer.out_features - 1)