import React, { useRef, useState } from "react";
import Webcam from "react-webcam";
import axios from "axios";

const CameraCapture = ({ setPrediction }) => {

  const webcamRef = useRef(null);
  const [image, setImage] = useState(null);

  const capture = () => {
    const imageSrc = webcamRef.current.getScreenshot();
    setImage(imageSrc);
  };

  const sendToServer = async () => {
    const res = await fetch(image);
    const blob = await res.blob();

    const formData = new FormData();
    formData.append("image", blob, "capture.jpg");

    const response = await axios.post(
      "http://127.0.0.1:8000/api/predict/",
      formData
    );

    setPrediction(response.data);
  };

  return (
    <div className="flex flex-col items-center gap-3">

      <Webcam
        ref={webcamRef}
        screenshotFormat="image/jpeg"
        className="rounded-xl"
      />

      <button
        onClick={capture}
        className="bg-blue-600 text-white px-4 py-2 rounded"
      >
        Capture
      </button>

      {image && (
        <>
          <img src={image} alt="preview" className="w-48 rounded-lg" />

          <button
            onClick={sendToServer}
            className="bg-green-600 text-white px-4 py-2 rounded"
          >
            Predict Disease
          </button>
        </>
      )}

    </div>
  );
};

export default CameraCapture;