import cv2
import numpy as np
from PIL import Image
import os
import sys
import time

# Add parent directory to the system path
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..', 'RPI_src'))

from node_classes.camera_node import CameraNodeManager

PARENT_DIRECTORY = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'resources')

class TestCameraNodeManager(CameraNodeManager):
    def initPresetFrames(self, directory, file_type, displayFrames=False, imagesInpt=True) -> None:
        self.frameCount = 1
        self.folder = os.path.join(PARENT_DIRECTORY, directory)
        self.file_type = file_type
        self.numFiles = len(os.listdir(self.folder))
        self.displayFrames = displayFrames
        self.ttc = None
        self.ttcCount = 0
        self.sysActive = True
    
    def getTestFile(self) -> str:
        return os.path.join(self.folder, str(self.frameCount) + "." + str(self.file_type))
    
    def getFrame(self) -> np.array:
        return self.frame
    
    def displayBoundingBoxes(self, boxes, displayName="detections", singleBox=False):

        # Don't show bounding boxes
        if not self.displayFrames:
            return
        image = self.frame.copy()
        h, w = image.shape[:2]
        left = w // 3
        right = 2 * w // 3

        # Draw lines to determine where bboxes are
        cv2.line(image, (left, 0), (left, h), (255,0,0), 2)
        cv2.line(image, (right, 0), (right, h), (255,0,0), 2)

        if singleBox:
            boxes = [boxes]

        for box in boxes:
            box = np.array(box)
            ymin, xmin, ymax, xmax = box.flatten()

            # Convert normalized coords → pixel coords
            x1 = int(xmin)
            y1 = int(ymin)
            x2 = int(xmax)
            y2 = int(ymax)

            # Draw rectangle
            cv2.rectangle(image, (x1, y1), (x2, y2), (0,255,0), 2)

        # Show result
        cv2.imshow(displayName, image)
        cv2.waitKey(0)

        
    # Override the capture frames method
    def captureFrame(self) -> None:
        path = self.getTestFile()
        if os.path.exists(path):
            image = cv2.imread(path)
            self.frame = image
            self.framePath = path
            if  self.frameCount == 2:
                self.numObjects = len(self.trackerInfo)
            self.frameCount += 1


        elif self.frameCount > self.numFiles:
            assert self.ttcCount > (self.numFiles/2)
            cv2.destroyAllWindows()
            self.sysActive = False
        else:
            assert os.path.exists(path)


    def setObjectInfo(self, bboxes: list[np.array]) -> None:
        """
        Used to manually set object info for testing
        Useful for testing specefic box sizes
        """
        self.trackerInfo = []
        h, w = self.frame.shape[:2]
        count = 0
        currentTime = time.time() * 1000
        for box in bboxes:
            count += 1
            box[0] = box[0] * h
            box[1] = box[1] * w
            box[2] = box[2] * h
            box[3] = box[3] * w

            objectDict = { "tracker_id": count, 
                    "currentBox": box,
                    "prevBox" : None,
                    "tracker": None,
                    "prevFrameTime": None,
                    "currentFrameTime": currentTime, 
                    "age": 0,
                    "negativeTTCCount": 0
                    }
            self.trackerInfo.append(objectDict)

    def updateObjectInfo(self, bboxes: list[np.array]):
        """
        Updates the trackerInfo list with new bboxes
        """
        h, w = self.frame.shape[:2]
        currentTime = time.time() * 1000
        for i in range(len(bboxes)):
            box = bboxes[i]
            box[0] = box[0] * h
            box[1] = box[1] * w
            box[2] = box[2] * h
            box[3] = box[3] * w

            # Update time and bbox
            trackerObj = self.trackerInfo[i]
            trackerObj["prevFrameTime"] = trackerObj["currentFrameTime"]
            trackerObj["currentFrameTime"] = currentTime

            trackerObj["prevBox"] = trackerObj["currentBox"]
            trackerObj["currentBox"] = box


    def uploadData(self, data: list[int]):
        self.ttc = data
        self.testTracking()

    def testTracking(self):
        """
        Determine that we can get a ttc and that bad ttc >0 for consecutive frames are removed
        """
        
        assert self.ttc is not None

        for value in self.ttc:
            if value != float("inf"):
                self.ttcCount += 1

        if (self.frameCount -2) % 3 == 0:
            newCount = len(self.trackerInfo)
            assert newCount < self.numObjects 
            self.numObjects = newCount

            




        


