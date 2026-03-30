import cv2 # package name opencv-contrib-python
import numpy as np
import platform
import os
import time
from PIL import Image
from itertools import count

if platform.system() != 'Darwin':
    # On Mac
    import tflite_runtime.interpreter as tflite 
else:
    # On Windows/Linux
    import tensorflow as tf 
    tflite = tf.lite

script_path = os.path.abspath(__file__)
script_dir = os.path.dirname(script_path)
MODEL_PATH_FROM_PARENT = "resources/ssd_mobilenet.tflite"

TRACKERS = {
    "KCF": cv2.TrackerKCF_create,
    "CSRT": cv2.TrackerCSRT_create,
    "MOSSE":  cv2.legacy.TrackerMOSSE_create
}

TRACKER_CONSTRUCTOR = TRACKERS["MOSSE"]
model_path = os.path.join(script_dir, MODEL_PATH_FROM_PARENT)

MODEL_INPUT_SHAPE =  (300, 300) # Height x Width


class CameraNodeManager:
    def __init__(self):

        # init for obstacle Detection model
        self.interpreter = tflite.Interpreter(model_path=model_path)
        self.interpreter.allocate_tensors()
        # Find out where the input and output tensros are
        self.input_details = self.interpreter.get_input_details()
        self.output_details = self.interpreter.get_output_details()

        # init some needed values
        self.frame = None
        self.trackerInfo = []
        self.id_counter = count(1)
        self.sysActive = False

        # init camera

    def captureFrame(self) -> None:
        """
        Capture live frame, convert to np.array 
        and set as self.frame
        """
        pass
        

    def processFrame(self, size=MODEL_INPUT_SHAPE, type=np.uint8) -> np.array:
        """
        Resize the frame to be interpted by a ml model such as ssd_mobilenet
        """
        array = cv2.resize(self.frame, size) 
        array = np.expand_dims(array, axis=0).astype(type)
        return array

    def objectDetection(self, frame: np.array, minConfidence=0.4, maxBoxes=5) -> list[np.array]:
        """
        Find objects in an image using ssd_mobilenet, only accept bounding
        boxes with at least a confidence score of minConfidence
        """
        self.interpreter.set_tensor(self.input_details[0]['index'], frame)
        self.interpreter.invoke()
        boxes = self.interpreter.get_tensor(self.output_details[0]['index'])[0]
        scores = self.interpreter.get_tensor(self.output_details[2]['index'])[0]
        numOfBoxes = int(self.interpreter.get_tensor(self.output_details[3]['index'])[0])

        bboxes = []

        # Only get boxes with at least minConfidence
        for i in range(numOfBoxes):
            if scores[i] > minConfidence:
                bboxes.append(boxes[i])
        
        # Reduce number of bboxes based on scores
        if len(bboxes) > maxBoxes:
            valid = [(boxes[i], scores[i]) for i in range(numOfBoxes) if scores[i] > minConfidence]
            valid = sorted(valid, key=lambda x: x[1], reverse=True)[:maxBoxes]
            bboxes = [b for b, _ in valid]
        return self.numpyArrayToTuple(bboxes)
    
    def numpyArrayToTuple(self, bboxes: list[np.array]) -> list[list[float]]:
        """
        Converts a Numpy array of a bounding box into a tuples of ymin, xmin, ymax, xmax
        """
        convertedBoxes = []
        for box in bboxes:
            convertedBox = []
            ymin, xmin, ymax, xmax = box

            h, w = self.frame.shape[:2]

            convertedBox.append(int(ymin * h))
            convertedBox.append(int(xmin * w))
            convertedBox.append(int(ymax * h))
            convertedBox.append(int(xmax * w))
            convertedBoxes.append(convertedBox)

        return convertedBoxes


    def addNewTracker(self, box: np.array) -> None:
        """
        Adds new object to self.trackerInfo 

        box: bounding box to initilaze tracker
        """
        tracker = TRACKER_CONSTRUCTOR()
        objectDict = { "tracker_id": next(self.id_counter), 
                    "currentBox": box,
                    "prevBox" : None,
                    "tracker": tracker,
                    "prevFrameTime": None,
                    "currentFrameTime": time.time() * 1000,
                    "age": 0,
                    "negativeTTCCount": 0
                    }
        tracker.init(self.frame, box)
        self.trackerInfo.append(objectDict)


    def updateTrackers(self, expirationAge=3) -> None:
        """
        Update the tracker of each object to determine new position

        Increment the age of the objext if it can't be found, if the 
        object can't be found for expirationAge consecutive frames then
        the object is removed from the tracking list
        """
        validTrackers = []
        for objectInfo in self.trackerInfo:
            tracker = objectInfo["tracker"]
            ok, bbox = tracker.update(self.frame)
            if ok:
                objectInfo["prevBox"] = objectInfo["currentBox"]
                objectInfo["currentBox"] = bbox
                objectInfo["age"] = 0 
                objectInfo["prevFrameTime"] = objectInfo["currentFrameTime"]
                objectInfo["currentFrameTime"] = time.time() * 1000
            else:
                objectInfo["age"] += 1

                # set previous box to None so that we don't calc TTC for this frame
                objectInfo["prevBox"] = None
                if objectInfo["age"] >= expirationAge:
                    continue
            validTrackers.append(objectInfo)
            
            self.displayBoundingBoxes(objectInfo["currentBox"], displayName="TrackerUpdate", singleBox=True)

        self.trackerInfo = validTrackers

            
    def determineIOU(self, boxA: np.array, boxB: np.array) -> float:
        """
        Intersection over union is used to determine how well bounding boxes overlap
        in other words if there is litte overlap between frames -> probably not the same 
        object
        """
        # determine the (x, y)-coordinates of the intersection rectangle
        xA = max(boxA[0], boxB[0])
        yA = max(boxA[1], boxB[1])
        xB = min(boxA[2], boxB[2])
        yB = min(boxA[3], boxB[3])
        # compute the area of intersection rectangle
        interArea = max(0, xB - xA + 1) * max(0, yB - yA + 1)
        # compute the area of both the prediction and ground-truth
        # rectangles
        boxAArea = (boxA[2] - boxA[0] + 1) * (boxA[3] - boxA[1] + 1)
        boxBArea = (boxB[2] - boxB[0] + 1) * (boxB[3] - boxB[1] + 1)
        # compute the intersection over union by taking the intersection
        # area and dividing it by the sum of prediction + ground-truth
        # areas - the intersection area
        iou = interArea / float(boxAArea + boxBArea - interArea)
        # return the intersection over union value
        return iou
    

    def displayBoundingBoxes(self, boxes, displayName="detections", singleBox=False):
        """To be overriden by test class"""
        pass


    def boxesMatch(self, boxA: np.array, boxB: np.array, threshold=0.3) -> bool:
        """
        Determine if two bounding boxes are the same or different using intersection over union
        """
        return self.determineIOU(boxA, boxB) > threshold

    
    def calcTTC(self) -> list[int]:
        """
        Calculate the time till collision (TTC) for each third of the frame

        output:
        The minimum TTC for each third of the frame [leftTTC, MiddleTTC, RightTTC]
        """
        frameWidth = self.frame.shape[1]
        leftFrameMax = frameWidth /3
        middleFrameMax = frameWidth * 2/3

        directionalTTC = [float('inf'), float('inf'), float('inf')]
        validTrackers = []
        for trackerObj in self.trackerInfo:
            if trackerObj["prevBox"] is None:
                validTrackers.append(trackerObj)
                continue

            deltaTime = trackerObj["currentFrameTime"] - trackerObj["prevFrameTime"]
            ymin, xmin, ymax, xmax = trackerObj["currentBox"]
            pymin, pxmin, pymax, pxmax = trackerObj["prevBox"]

            currentWidth = xmax - xmin
            prevWidth = pxmax - pxmin
            deltaWidth = currentWidth - prevWidth

            if deltaWidth <= 0:
                trackerObj["negativeTTCCount"] += 1
                if trackerObj["negativeTTCCount"] < 3:
                    validTrackers.append(trackerObj)
                continue

            
            trackerObj["negativeTTCCount"] = 0 

            ttc = round((prevWidth/ deltaWidth) * deltaTime)
            # overlaps left third
            if xmin < leftFrameMax:
                directionalTTC[0] = min(directionalTTC[0], ttc)

            # overlaps middle third
            if xmax > leftFrameMax and xmin < middleFrameMax:
                directionalTTC[1] = min(directionalTTC[1], ttc)

            # overlaps right third
            if xmax > middleFrameMax:
                directionalTTC[2] = min(directionalTTC[2], ttc)
                
            validTrackers.append(trackerObj)

        self.trackerInfo = validTrackers
        print(f"TTC is: {directionalTTC}")
        return directionalTTC

            
    def uploadData(self, data: list[int]):
        """
        Uploads all the data to the DB
        """
        pass


    def obstacleDetection(self) -> None:
        """
        When the system is active, determine the TTC from live video
        and upload the data to the database
        """

        self.captureFrame()
        # Assure that frame is not empty
        if self.frame is not None:
            # inital frame
            resizedFrame = self.processFrame()
            boxes = self.objectDetection(resizedFrame)
            self.displayBoundingBoxes(boxes, displayName="ObjectDetection")
            for box in boxes:
                self.addNewTracker(box)

            OBJECT_DETECTION_FRAME = 3
            objectDectectionFrameCount = 0
            while self.sysActive:
                print(f"The num of tracked obj is {len(self.trackerInfo)}")
                self.captureFrame()
                # Assure that frame is not empty
                if self.frame is not None:
                    self.updateTrackers()

                    # detect objects every OBJECT_DETECTION_FRAME
                    if objectDectectionFrameCount < OBJECT_DETECTION_FRAME:
                        objectDectectionFrameCount += 1
                    else:
                        objectDectectionFrameCount = 0
                        resizedFrame = self.processFrame()
                        boxes = self.objectDetection(resizedFrame)
                        self.displayBoundingBoxes(boxes, displayName="ObjectDetection")

                        # Determine if which tracker boxes are in detected boxes
                        for box in boxes:
                            found = False
                            for trackerObj in self.trackerInfo:
                                if self.boxesMatch(box, trackerObj["currentBox"]):
                                    # refresh to avoid drifting with tracker
                                    trackerObj["prevBox"] = trackerObj["currentBox"]
                                    trackerObj["currentBox"] = box
                                    trackerObj["prevFrameTime"] = trackerObj["currentFrameTime"]
                                    trackerObj["currentFrameTime"] = time.time() * 1000
                                    tracker = TRACKER_CONSTRUCTOR()
                                    trackerObj["tracker"] =tracker
                                    tracker.init(self.frame, box)
                                    trackerObj["age"] = 0
                                    # Not new box, move to next
                                    found = True
                                    break
                                    
                            if not found:
                                self.addNewTracker(box)

                    ttcValues = self.calcTTC()
                    self.uploadData(ttcValues) 