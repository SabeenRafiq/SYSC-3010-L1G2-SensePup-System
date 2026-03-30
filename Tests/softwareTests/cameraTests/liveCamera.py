import cv2

def run_live_camera():

    cap = cv2.VideoCapture(0)
    # Check if the camera opened successfully
    if not cap.isOpened():
        print("Error: Could not open video stream or file")
        return

    while True:
        # Capture frame-by-frame
        ret, frame = cap.read()

        if not ret:
            print("Can't receive frame (stream end?). Exiting ...")
            break

        # Optional: Perform processing on the frame (e.g., convert to grayscale)
        # gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # Display the resulting frame
        # You can replace 'frame' with 'gray' to display the processed frame
        cv2.imshow('Live Camera Feed', frame)

        # Press 'q' on the keyboard to exit the loop
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    # Release the capture object and destroy all windows
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    run_live_camera()