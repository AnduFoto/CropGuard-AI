// import React, { useState, useRef, useEffect } from "react";
// import axios from "axios";
// import Webcam from "react-webcam";
// import {
//   FiUploadCloud,
//   FiCamera,
//   FiCheckCircle,
//   FiRefreshCw,
//   FiCpu,
//   FiX,
//   FiCopy,
//   FiShare2,
//   FiDownload,
//   FiMaximize2,
//   FiClock,
//   FiTrash2,
//   FiChevronDown,
//   FiChevronUp,
//   FiFolder  // Replaced FiHistory with FiFolder
// } from "react-icons/fi";
// import { motion, AnimatePresence } from "framer-motion";

// // Animated Text Component
// const AnimatedText = ({ text, speed = 30, onComplete }) => {
//   const [displayedText, setDisplayedText] = useState("");
//   const [currentIndex, setCurrentIndex] = useState(0);
//   const [isComplete, setIsComplete] = useState(false);

//   useEffect(() => {
//     if (!text) return;
//     setDisplayedText("");
//     setCurrentIndex(0);
//     setIsComplete(false);
//   }, [text]);

//   useEffect(() => {
//     if (!text || currentIndex >= text.length) {
//       if (currentIndex === text.length && !isComplete) {
//         setIsComplete(true);
//         if (onComplete) onComplete();
//       }
//       return;
//     }
    
//     const timer = setTimeout(() => {
//       setDisplayedText(prev => prev + text[currentIndex]);
//       setCurrentIndex(prev => prev + 1);
//     }, speed);
    
//     return () => clearTimeout(timer);
//   }, [text, currentIndex, speed, onComplete, isComplete]);

//   if (!text) return null;

//   return (
//     <div className="whitespace-pre-wrap break-words font-light leading-relaxed text-gray-200">
//       {displayedText}
//       {!isComplete && (
//         <motion.span
//           animate={{ opacity: [1, 0] }}
//           transition={{ duration: 0.8, repeat: Infinity }}
//           className="inline-block w-0.5 h-5 bg-emerald-400 ml-1 align-middle"
//         />
//       )}
//     </div>
//   );
// };

// // Loading Skeleton
// const LoadingSkeleton = () => (
//   <div className="space-y-3">
//     <motion.div
//       animate={{ opacity: [0.3, 0.6, 0.3] }}
//       transition={{ duration: 1.5, repeat: Infinity }}
//       className="h-6 bg-white/5 rounded-lg w-3/4"
//     />
//     <motion.div
//       animate={{ opacity: [0.3, 0.6, 0.3] }}
//       transition={{ duration: 1.5, repeat: Infinity, delay: 0.2 }}
//       className="h-4 bg-white/5 rounded-lg w-full"
//     />
//     <motion.div
//       animate={{ opacity: [0.3, 0.6, 0.3] }}
//       transition={{ duration: 1.5, repeat: Infinity, delay: 0.4 }}
//       className="h-4 bg-white/5 rounded-lg w-5/6"
//     />
//   </div>
// );

// const UploadPredict = () => {
//   const webcamRef = useRef(null);
//   const [cameraOn, setCameraOn] = useState(false);
//   const [selectedFile, setSelectedFile] = useState(null);
//   const [preview, setPreview] = useState(null);
//   const [prediction, setPrediction] = useState(null);
//   const [history, setHistory] = useState([]);
//   const [loading, setLoading] = useState(false);
//   const [scanningProgress, setScanningProgress] = useState(0);
//   const [solutionComplete, setSolutionComplete] = useState(false);
//   const [copied, setCopied] = useState(false);
//   const [copiedIndex, setCopiedIndex] = useState(null);
//   const [showHistory, setShowHistory] = useState(true);

//   const videoConstraints = {
//     width: 1280,
//     height: 720,
//     facingMode: "environment"
//   };

//   // Simulate scanning animation
//   useEffect(() => {
//     let interval;
//     if (loading) {
//       setScanningProgress(0);
//       interval = setInterval(() => {
//         setScanningProgress(prev => {
//           if (prev >= 100) {
//             clearInterval(interval);
//             return 100;
//           }
//           return prev + 2;
//         });
//       }, 50);
//     } else {
//       setScanningProgress(0);
//     }
//     return () => clearInterval(interval);
//   }, [loading]);

//   const handleFileChange = (e) => {
//     if (e.target.files[0]) handleFile(e.target.files[0]);
//   };

//   const handleFile = (file) => {
//     setSelectedFile(file);
//     setPrediction(null);
//     setSolutionComplete(false);

//     const reader = new FileReader();
//     reader.onloadend = () => setPreview(reader.result);
//     reader.readAsDataURL(file);
//   };

//   const capturePhoto = () => {
//     const imageSrc = webcamRef.current.getScreenshot();
//     if (!imageSrc) return;

//     setPreview(imageSrc);
//     setCameraOn(false);

//     fetch(imageSrc)
//       .then(res => res.blob())
//       .then(blob => {
//         const file = new File([blob], "camera_capture.jpg", { type: "image/jpeg" });
//         setSelectedFile(file);
//       });
//   };

//   const handleSubmit = async (e) => {
//     e.preventDefault();
//     if (!selectedFile) return;

//     const formData = new FormData();
//     formData.append("image", selectedFile);

//     try {
//       setLoading(true);
//       const res = await axios.post(
//         "http://127.0.0.1:8000/api/predict/",
//         formData,
//         { headers: { "Content-Type": "multipart/form-data" } }
//       );
      
//       setPrediction(res.data);
      
//       // Add to history with full result data
//       setHistory(prev => [
//         {
//           ...res.data,
//           preview,
//           fileName: selectedFile.name,
//           timestamp: Date.now()
//         },
//         ...prev
//       ]);

//     } catch (err) {
//       console.error("Error:", err);
//     } finally {
//       setLoading(false);
//     }
//   };

//   const removeFromHistory = (indexToRemove) => {
//     setHistory(prev => prev.filter((_, index) => index !== indexToRemove));
//   };

//   const clearHistory = () => {
//     setHistory([]);
//   };

//   const formatDiseaseName = (disease) => {
//     return disease ? disease.replace("Potato___", "").replaceAll("_", " ") : "";
//   };

//   const formatTime = (timestamp) => {
//     const date = new Date(timestamp);
//     return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
//   };

//   const formatDate = (timestamp) => {
//     const date = new Date(timestamp);
//     return date.toLocaleDateString([], { month: 'short', day: 'numeric' });
//   };

//   const copyToClipboard = (text, index = null) => {
//     navigator.clipboard.writeText(text);
//     if (index !== null) {
//       setCopiedIndex(index);
//       setTimeout(() => setCopiedIndex(null), 2000);
//     } else {
//       setCopied(true);
//       setTimeout(() => setCopied(false), 2000);
//     }
//   };

//   const downloadSolution = (solution, diseaseName) => {
//     const blob = new Blob([solution], { type: 'text/plain' });
//     const url = URL.createObjectURL(blob);
//     const a = document.createElement('a');
//     a.href = url;
//     a.download = `treatment-${formatDiseaseName(diseaseName)}.txt`;
//     a.click();
//   };

//   const hasValidSolution = (solution) => {
//     return solution && solution.trim() !== "" && !solution.includes("not available");
//   };

//   // Group history by date
//   const groupedHistory = history.reduce((groups, item) => {
//     const date = formatDate(item.timestamp);
//     if (!groups[date]) {
//       groups[date] = [];
//     }
//     groups[date].push(item);
//     return groups;
//   }, {});

//   return (
//     <div className="min-h-screen bg-[#0f0f0f] text-white flex flex-col">
//       {/* DeepSeek-style header */}
//       <header className="border-b border-white/5 bg-[#1a1a1a]/50 backdrop-blur-xl sticky top-0 z-50">
//         <div className="max-w-5xl mx-auto px-6 py-4 flex items-center justify-between">
//           <div className="flex items-center gap-3">
//             <div className="w-8 h-8 bg-gradient-to-br from-emerald-500 to-teal-600 rounded-lg flex items-center justify-center">
//               <FiCpu className="w-4 h-4 text-white" />
//             </div>
//             <h1 className="text-xl font-semibold text-white/90">CropHealth AI</h1>
//           </div>
//           <div className="flex items-center gap-2 text-sm text-white/40">
//             <span className="w-2 h-2 bg-emerald-500 rounded-full animate-pulse" />
//             <span>AI Ready</span>
//           </div>
//         </div>
//       </header>

//       <div className="flex-1 max-w-5xl mx-auto px-6 py-8 w-full">
//         <div className="space-y-8">
          
//           {/* History Section - ABOVE the upload area */}
//           {history.length > 0 && (
//             <motion.div
//               initial={{ opacity: 0, y: -20 }}
//               animate={{ opacity: 1, y: 0 }}
//               className="bg-[#1a1a1a] rounded-2xl border border-white/5 overflow-hidden"
//             >
//               {/* History Header */}
//               <div 
//                 className="flex items-center justify-between p-4 cursor-pointer hover:bg-white/5 transition-colors"
//                 onClick={() => setShowHistory(!showHistory)}
//               >
//                 <div className="flex items-center gap-2">
//                   <FiFolder className="text-emerald-400" /> {/* Changed from FiHistory to FiFolder */}
//                   <h3 className="text-white font-medium">Previous Analyses</h3>
//                   <span className="text-xs bg-emerald-500/20 px-2 py-0.5 rounded-full text-emerald-400">
//                     {history.length}
//                   </span>
//                 </div>
//                 <button className="text-white/40 hover:text-white/60">
//                   {showHistory ? <FiChevronUp /> : <FiChevronDown />}
//                 </button>
//               </div>

//               {/* History List - Shows full original results */}
//               <AnimatePresence>
//                 {showHistory && (
//                   <motion.div
//                     initial={{ height: 0 }}
//                     animate={{ height: "auto" }}
//                     exit={{ height: 0 }}
//                     transition={{ duration: 0.3 }}
//                     className="overflow-hidden"
//                   >
//                     <div className="max-h-[600px] overflow-y-auto border-t border-white/5 p-4 space-y-6">
//                       {Object.entries(groupedHistory).map(([date, items]) => (
//                         <div key={date} className="space-y-3">
//                           <div className="sticky top-0 bg-[#1a1a1a] py-2">
//                             <span className="text-xs text-white/30 font-mono">{date}</span>
//                           </div>
//                           {items.map((item, index) => {
//                             const itemIndex = history.findIndex(h => h.timestamp === item.timestamp);
//                             return (
//                               <motion.div
//                                 key={item.timestamp}
//                                 initial={{ opacity: 0, x: -20 }}
//                                 animate={{ opacity: 1, x: 0 }}
//                                 className="bg-white/5 rounded-xl p-4 space-y-3 border border-white/5"
//                               >
//                                 {/* Header with image and disease name */}
//                                 <div className="flex gap-3">
//                                   <img
//                                     src={item.preview}
//                                     alt=""
//                                     className="w-16 h-16 rounded-lg object-cover ring-2 ring-white/5"
//                                   />
//                                   <div className="flex-1">
//                                     <div className="flex items-center justify-between">
//                                       <h4 className="text-white font-semibold text-lg">
//                                         {formatDiseaseName(item.disease)}
//                                       </h4>
//                                       <span className="text-emerald-400 font-mono text-sm">
//                                         {(item.confidence * 100).toFixed(1)}% confidence
//                                       </span>
//                                     </div>
//                                     <div className="flex items-center gap-2 mt-1">
//                                       <FiClock className="w-3 h-3 text-white/30" />
//                                       <p className="text-white/30 text-xs">
//                                         {formatTime(item.timestamp)}
//                                       </p>
//                                     </div>
//                                   </div>
//                                 </div>

//                                 {/* Full Solution - exactly as originally shown */}
//                                 {hasValidSolution(item.solution) && (
//                                   <div className="bg-black/20 rounded-lg p-3 border border-white/5">
//                                     <p className="text-white/90 text-sm whitespace-pre-line leading-relaxed">
//                                       {item.solution}
//                                     </p>
//                                   </div>
//                                 )}

//                                 {/* Action buttons for history item */}
//                                 <div className="flex items-center justify-end gap-2 pt-2 border-t border-white/5">
//                                   <button
//                                     onClick={() => copyToClipboard(item.solution, itemIndex)}
//                                     className="p-2 hover:bg-white/5 rounded-lg transition-colors text-white/40 hover:text-white/60"
//                                   >
//                                     {copiedIndex === itemIndex ? 
//                                       <FiCheckCircle className="w-4 h-4 text-emerald-400" /> : 
//                                       <FiCopy className="w-4 h-4" />
//                                     }
//                                   </button>
//                                   <button
//                                     onClick={() => downloadSolution(item.solution, item.disease)}
//                                     className="p-2 hover:bg-white/5 rounded-lg transition-colors text-white/40 hover:text-white/60"
//                                   >
//                                     <FiDownload className="w-4 h-4" />
//                                   </button>
//                                   <button
//                                     onClick={() => removeFromHistory(itemIndex)}
//                                     className="p-2 hover:bg-white/5 rounded-lg transition-colors text-red-400/40 hover:text-red-400"
//                                   >
//                                     <FiTrash2 className="w-4 h-4" />
//                                   </button>
//                                 </div>
//                               </motion.div>
//                             );
//                           })}
//                         </div>
//                       ))}
                      
//                       {/* Clear all button */}
//                       {history.length > 1 && (
//                         <div className="pt-2 flex justify-end">
//                           <button
//                             onClick={clearHistory}
//                             className="text-xs text-white/30 hover:text-white/50 transition-colors flex items-center gap-1"
//                           >
//                             <FiTrash2 className="w-3 h-3" />
//                             Clear all history
//                           </button>
//                         </div>
//                       )}
//                     </div>
//                   </motion.div>
//                 )}
//               </AnimatePresence>
//             </motion.div>
//           )}

//           {/* Upload/Camera Options - BELOW history */}
//           <div className="space-y-4">
//             {/* Upload Area */}
//             {!preview && !loading && !prediction && (
//               <motion.div
//                 initial={{ opacity: 0 }}
//                 animate={{ opacity: 1 }}
//                 className="bg-[#1a1a1a] rounded-2xl border border-white/5 p-8"
//               >
//                 <form onSubmit={handleSubmit} className="space-y-6">
//                   {/* Camera/Upload Options */}
//                   {!cameraOn ? (
//                     <div className="text-center space-y-6">
//                       <div className="w-20 h-20 mx-auto bg-gradient-to-br from-emerald-500/10 to-teal-500/10 rounded-2xl flex items-center justify-center border border-white/5">
//                         <FiUploadCloud className="w-10 h-10 text-white/20" />
//                       </div>
                      
//                       <div>
//                         <p className="text-white/60 mb-2">Upload or capture a potato leaf image</p>
//                         <p className="text-sm text-white/30">Supports JPG, PNG • Max 10MB</p>
//                       </div>

//                       <div className="flex items-center justify-center gap-4">
//                         <button
//                           type="button"
//                           onClick={() => setCameraOn(true)}
//                           className="px-6 py-3 bg-white/5 hover:bg-white/10 rounded-xl text-white/80 transition-colors flex items-center gap-2"
//                         >
//                           <FiCamera className="w-4 h-4" />
//                           Use Camera
//                         </button>

//                         <label className="px-6 py-3 bg-emerald-500 hover:bg-emerald-600 rounded-xl text-white transition-colors flex items-center gap-2 cursor-pointer">
//                           <FiUploadCloud className="w-4 h-4" />
//                           Browse Files
//                           <input
//                             type="file"
//                             accept="image/*"
//                             onChange={handleFileChange}
//                             className="hidden"
//                           />
//                         </label>
//                       </div>
//                     </div>
//                   ) : (
//                     <div className="space-y-4">
//                       <div className="relative">
//                         <Webcam
//                           ref={webcamRef}
//                           screenshotFormat="image/jpeg"
//                           screenshotQuality={1}
//                           mirrored={false}
//                           videoConstraints={videoConstraints}
//                           className="w-full rounded-xl border border-white/5"
//                         />
//                         <div className="absolute top-3 left-3 flex items-center gap-2 bg-black/50 backdrop-blur-sm px-3 py-1.5 rounded-full">
//                           <span className="w-2 h-2 bg-red-500 rounded-full animate-pulse" />
//                           <span className="text-xs text-white/80">LIVE</span>
//                         </div>
//                       </div>

//                       <div className="flex items-center justify-center gap-3">
//                         <button
//                           type="button"
//                           onClick={capturePhoto}
//                           className="px-6 py-2.5 bg-emerald-500 hover:bg-emerald-600 rounded-lg text-white transition-colors"
//                         >
//                           Capture Photo
//                         </button>
//                         <button
//                           type="button"
//                           onClick={() => setCameraOn(false)}
//                           className="px-6 py-2.5 bg-white/5 hover:bg-white/10 rounded-lg text-white/80 transition-colors"
//                         >
//                           Cancel
//                         </button>
//                       </div>
//                     </div>
//                   )}
//                 </form>
//               </motion.div>
//             )}

//             {/* Current Chat Area */}
//             <div className="space-y-6">
//               {/* User Message - Uploaded Image */}
//               <AnimatePresence mode="wait">
//                 {preview && (
//                   <motion.div
//                     initial={{ opacity: 0, y: 20 }}
//                     animate={{ opacity: 1, y: 0 }}
//                     exit={{ opacity: 0, y: -20 }}
//                     className="flex justify-end"
//                   >
//                     <div className="max-w-[70%] bg-[#1a1a1a] rounded-2xl rounded-tr-sm p-3 border border-white/5">
//                       <div className="relative group">
//                         <img
//                           src={preview}
//                           alt="Upload"
//                           className="max-h-64 rounded-lg object-contain"
//                         />
//                         <button
//                           onClick={() => {
//                             setPreview(null);
//                             setSelectedFile(null);
//                             setPrediction(null);
//                           }}
//                           className="absolute top-2 right-2 bg-red-500/80 hover:bg-red-600 text-white p-1.5 rounded-lg opacity-0 group-hover:opacity-100 transition-opacity"
//                         >
//                           <FiX className="w-4 h-4" />
//                         </button>
//                       </div>
//                       <p className="text-xs text-white/40 mt-2">
//                         {selectedFile?.name || "Captured image"}
//                       </p>
//                     </div>
//                   </motion.div>
//                 )}
//               </AnimatePresence>

//               {/* AI Response - Current Prediction */}
//               <AnimatePresence mode="wait">
//                 {loading ? (
//                   <motion.div
//                     initial={{ opacity: 0, y: 20 }}
//                     animate={{ opacity: 1, y: 0 }}
//                     exit={{ opacity: 0 }}
//                     className="bg-[#1a1a1a] rounded-2xl rounded-tl-sm p-6 border border-white/5 max-w-[80%]"
//                   >
//                     <div className="flex items-center gap-3 mb-4">
//                       <div className="w-8 h-8 bg-emerald-500/20 rounded-full flex items-center justify-center">
//                         <FiCpu className="w-4 h-4 text-emerald-400" />
//                       </div>
//                       <span className="text-sm text-white/40">AI is analyzing...</span>
//                     </div>
                    
//                     {/* Progress bar */}
//                     <div className="h-1 bg-white/5 rounded-full overflow-hidden mb-4">
//                       <motion.div
//                         className="h-full bg-gradient-to-r from-emerald-500 to-teal-500"
//                         initial={{ width: 0 }}
//                         animate={{ width: `${scanningProgress}%` }}
//                         transition={{ duration: 0.5 }}
//                       />
//                     </div>
                    
//                     <LoadingSkeleton />
//                   </motion.div>
//                 ) : prediction ? (
//                   <motion.div
//                     initial={{ opacity: 0, y: 20 }}
//                     animate={{ opacity: 1, y: 0 }}
//                     exit={{ opacity: 0 }}
//                     className="bg-[#1a1a1a] rounded-2xl rounded-tl-sm p-6 border border-white/5 max-w-[90%]"
//                   >
//                     {/* AI Avatar */}
//                     <div className="flex items-center gap-3 mb-4">
//                       <div className="w-8 h-8 bg-emerald-500/20 rounded-full flex items-center justify-center">
//                         <FiCpu className="w-4 h-4 text-emerald-400" />
//                       </div>
//                       <span className="text-sm text-white/40">CropHealth AI</span>
//                     </div>

//                     {/* Disease Name with Confidence */}
//                     <div className="mb-6">
//                       <h2 className="text-2xl font-semibold text-white mb-2">
//                         {formatDiseaseName(prediction.disease)}
//                       </h2>
//                       <div className="flex items-center gap-2">
//                         <div className="h-2 w-32 bg-white/5 rounded-full overflow-hidden">
//                           <motion.div
//                             initial={{ width: 0 }}
//                             animate={{ width: `${prediction.confidence * 100}%` }}
//                             transition={{ duration: 1, delay: 0.5 }}
//                             className="h-full bg-gradient-to-r from-emerald-500 to-teal-500"
//                           />
//                         </div>
//                         <span className="text-sm text-emerald-400">
//                           {(prediction.confidence * 100).toFixed(1)}% confidence
//                         </span>
//                       </div>
//                     </div>

//                     {/* Solution */}
//                     {hasValidSolution(prediction.solution) && (
//                       <div className="space-y-4">
//                         <div className="prose prose-invert max-w-none">
//                           <AnimatedText 
//                             text={prediction.solution}
//                             speed={15}
//                             onComplete={() => setSolutionComplete(true)}
//                           />
//                         </div>

//                         {/* Action Buttons */}
//                         {solutionComplete && (
//                           <motion.div
//                             initial={{ opacity: 0 }}
//                             animate={{ opacity: 1 }}
//                             transition={{ delay: 0.3 }}
//                             className="flex items-center gap-2 pt-4 border-t border-white/5"
//                           >
//                             <button
//                               onClick={() => copyToClipboard(prediction.solution)}
//                               className="p-2 hover:bg-white/5 rounded-lg transition-colors text-white/40 hover:text-white/60"
//                             >
//                               {copied ? <FiCheckCircle className="w-4 h-4 text-emerald-400" /> : <FiCopy className="w-4 h-4" />}
//                             </button>
//                             <button
//                               onClick={() => downloadSolution(prediction.solution, prediction.disease)}
//                               className="p-2 hover:bg-white/5 rounded-lg transition-colors text-white/40 hover:text-white/60"
//                             >
//                               <FiDownload className="w-4 h-4" />
//                             </button>
//                             <button
//                               onClick={() => window.open(`https://twitter.com/intent/tweet?text=${encodeURIComponent(prediction.solution)}`)}
//                               className="p-2 hover:bg-white/5 rounded-lg transition-colors text-white/40 hover:text-white/60"
//                             >
//                               <FiShare2 className="w-4 h-4" />
//                             </button>
//                           </motion.div>
//                         )}
//                       </div>
//                     )}
//                   </motion.div>
//                 ) : null}
//               </AnimatePresence>
//             </div>

//             {/* Analyze Button */}
//             {preview && !loading && !prediction && (
//               <motion.div
//                 initial={{ opacity: 0 }}
//                 animate={{ opacity: 1 }}
//                 className="flex justify-center"
//               >
//                 <button
//                   onClick={handleSubmit}
//                   className="px-8 py-3 bg-gradient-to-r from-emerald-500 to-teal-500 hover:from-emerald-600 hover:to-teal-600 rounded-xl text-white font-medium transition-all transform hover:scale-105 flex items-center gap-2"
//                 >
//                   <FiCpu className="w-5 h-5" />
//                   Analyze with AI
//                 </button>
//               </motion.div>
//             )}

//             {/* New Analysis Button */}
//             {prediction && solutionComplete && (
//               <motion.div
//                 initial={{ opacity: 0 }}
//                 animate={{ opacity: 1 }}
//                 className="flex justify-center"
//               >
//                 <button
//                   onClick={() => {
//                     setPreview(null);
//                     setSelectedFile(null);
//                     setPrediction(null);
//                     setSolutionComplete(false);
//                   }}
//                   className="px-6 py-2.5 bg-white/5 hover:bg-white/10 rounded-lg text-white/80 transition-colors flex items-center gap-2"
//                 >
//                   <FiMaximize2 className="w-4 h-4" />
//                   New Analysis
//                 </button>
//               </motion.div>
//             )}
//           </div>
//         </div>
//       </div>

//       {/* Footer */}
//       <footer className="border-t border-white/5 mt-12 py-4">
//         <div className="max-w-5xl mx-auto px-6 text-center text-sm text-white/20">
//           CropHealth AI • Powered by Grobe-3 • 2026
//         </div>
//       </footer>
//     </div>
//   );
// };

// export default UploadPredict;


import { useState, useRef, useEffect, useCallback } from "react";
import Webcam from "react-webcam";
import { motion, AnimatePresence } from "framer-motion";

/* ─────────────────────────────────────────────────────────────
   INLINE SVG ICONS (replaces react-icons/fi)
───────────────────────────────────────────────────────────── */
const Svg = ({ children, size = 16 }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none"
    stroke="currentColor" strokeWidth={2} strokeLinecap="round" strokeLinejoin="round">
    {children}
  </svg>
);
const FiUploadCloud  = ({size=16}) => <Svg size={size}><polyline points="16 16 12 12 8 16"/><line x1="12" y1="12" x2="12" y2="21"/><path d="M20.39 18.39A5 5 0 0 0 18 9h-1.26A8 8 0 1 0 3 16.3"/></Svg>;
const FiCamera       = ({size=16}) => <Svg size={size}><path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/></Svg>;
const FiCheckCircle  = ({size=16}) => <Svg size={size}><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></Svg>;
const FiCpu          = ({size=16}) => <Svg size={size}><rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><line x1="9" y1="1" x2="9" y2="4"/><line x1="15" y1="1" x2="15" y2="4"/><line x1="9" y1="20" x2="9" y2="23"/><line x1="15" y1="20" x2="15" y2="23"/><line x1="20" y1="9" x2="23" y2="9"/><line x1="20" y1="14" x2="23" y2="14"/><line x1="1" y1="9" x2="4" y2="9"/><line x1="1" y1="14" x2="4" y2="14"/></Svg>;
const FiX            = ({size=16}) => <Svg size={size}><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></Svg>;
const FiCopy         = ({size=16}) => <Svg size={size}><rect x="9" y="9" width="13" height="13" rx="2" ry="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></Svg>;
const FiShare2       = ({size=16}) => <Svg size={size}><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><line x1="8.59" y1="13.51" x2="15.42" y2="17.49"/><line x1="15.41" y1="6.51" x2="8.59" y2="10.49"/></Svg>;
const FiDownload     = ({size=16}) => <Svg size={size}><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></Svg>;
const FiMaximize2    = ({size=16}) => <Svg size={size}><polyline points="15 3 21 3 21 9"/><polyline points="9 21 3 21 3 15"/><line x1="21" y1="3" x2="14" y2="10"/><line x1="3" y1="21" x2="10" y2="14"/></Svg>;
const FiClock        = ({size=16}) => <Svg size={size}><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></Svg>;
const FiTrash2       = ({size=16}) => <Svg size={size}><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2"/><line x1="10" y1="11" x2="10" y2="17"/><line x1="14" y1="11" x2="14" y2="17"/></Svg>;
const FiChevronDown  = ({size=16}) => <Svg size={size}><polyline points="6 9 12 15 18 9"/></Svg>;
const FiChevronUp    = ({size=16}) => <Svg size={size}><polyline points="18 15 12 9 6 15"/></Svg>;
const FiFolder       = ({size=16}) => <Svg size={size}><path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"/></Svg>;

/* ─────────────────────────────────────────────────────────────
   ANIMATED TEXT (Live streaming typewriter effect)
───────────────────────────────────────────────────────────── */
const AnimatedText = ({ text, speed = 30, onComplete }) => {
  const [displayedText, setDisplayedText] = useState("");
  const [currentIndex, setCurrentIndex] = useState(0);
  const [isComplete, setIsComplete] = useState(false);

  useEffect(() => {
    if (!text) return;
    setDisplayedText("");
    setCurrentIndex(0);
    setIsComplete(false);
  }, [text]);

  useEffect(() => {
    if (!text || currentIndex >= text.length) {
      if (currentIndex === text.length && !isComplete) {
        setIsComplete(true);
        if (onComplete) onComplete();
      }
      return;
    }
    
    const timer = setTimeout(() => {
      setDisplayedText(prev => prev + text[currentIndex]);
      setCurrentIndex(prev => prev + 1);
    }, speed);
    
    return () => clearTimeout(timer);
  }, [text, currentIndex, speed, onComplete, isComplete]);

  if (!text) return null;

  return (
    <div className="whitespace-pre-wrap break-words font-light leading-relaxed text-gray-200">
      {displayedText}
      {!isComplete && (
        <motion.span
          animate={{ opacity: [1, 0] }}
          transition={{ duration: 0.8, repeat: Infinity }}
          className="inline-block w-0.5 h-5 bg-emerald-400 ml-1 align-middle"
        />
      )}
    </div>
  );
};

/* ─────────────────────────────────────────────────────────────
   LOADING SKELETON
───────────────────────────────────────────────────────────── */
const LoadingSkeleton = () => (
  <div className="space-y-3">
    <motion.div
      animate={{ opacity: [0.3, 0.6, 0.3] }}
      transition={{ duration: 1.5, repeat: Infinity }}
      className="h-6 bg-white/5 rounded-lg w-3/4"
    />
    <motion.div
      animate={{ opacity: [0.3, 0.6, 0.3] }}
      transition={{ duration: 1.5, repeat: Infinity, delay: 0.2 }}
      className="h-4 bg-white/5 rounded-lg w-full"
    />
    <motion.div
      animate={{ opacity: [0.3, 0.6, 0.3] }}
      transition={{ duration: 1.5, repeat: Infinity, delay: 0.4 }}
      className="h-4 bg-white/5 rounded-lg w-5/6"
    />
  </div>
);

/* ─────────────────────────────────────────────────────────────
   MAIN COMPONENT
───────────────────────────────────────────────────────────── */
const UploadPredict = () => {
  const fileInputRef = useRef(null);
  const webcamRef = useRef(null);

  const [selectedFile, setSelectedFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [prediction, setPrediction] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [scanningProgress, setScanningProgress] = useState(0);
  const [solutionComplete, setSolutionComplete] = useState(false);
  const [copied, setCopied] = useState(false);
  const [copiedIndex, setCopiedIndex] = useState(null);
  const [showHistory, setShowHistory] = useState(true);
  const [expandedHistory, setExpandedHistory] = useState({});
  const [drag, setDrag] = useState(false);
  const [cameraOn, setCameraOn] = useState(false);

  const videoConstraints = {
    width: 1280,
    height: 720,
    facingMode: "environment"
  };

  /* scanning progress animation */
  useEffect(() => {
    let interval;
    if (loading) {
      setScanningProgress(0);
      interval = setInterval(() => {
        setScanningProgress((p) => {
          if (p >= 100) {
            clearInterval(interval);
            return 100;
          }
          return p + 2;
        });
      }, 50);
    } else {
      setScanningProgress(0);
    }
    return () => clearInterval(interval);
  }, [loading]);

  /* file handler */
  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (!file) return;
    setSelectedFile(file);
    setPrediction(null);
    setSolutionComplete(false);
    const reader = new FileReader();
    reader.onloadend = () => setPreview(reader.result);
    reader.readAsDataURL(file);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDrag(false);
    const file = e.dataTransfer.files[0];
    if (!file || !file.type.startsWith("image/")) return;
    setSelectedFile(file);
    setPrediction(null);
    setSolutionComplete(false);
    const reader = new FileReader();
    reader.onloadend = () => setPreview(reader.result);
    reader.readAsDataURL(file);
  };

  /* camera capture */
  const capturePhoto = () => {
    const imageSrc = webcamRef.current.getScreenshot();
    if (!imageSrc) return;

    setPreview(imageSrc);
    setCameraOn(false);

    fetch(imageSrc)
      .then((res) => res.blob())
      .then((blob) => {
        const file = new File([blob], "camera_capture.jpg", { type: "image/jpeg" });
        setSelectedFile(file);
        setPrediction(null);
        setSolutionComplete(false);
      });
  };

  /* submit */
  const handleSubmit = async (e) => {
    if (e) e.preventDefault();
    if (!selectedFile) return;
    const formData = new FormData();
    formData.append("image", selectedFile);
    try {
      setLoading(true);
      const res = await fetch("http://127.0.0.1:8000/api/predict/", {
        method: "POST", body: formData,
      });
      const data = await res.json();
      setPrediction(data);
      setHistory(prev => [{ ...data, preview, fileName: selectedFile.name, timestamp: Date.now() }, ...prev]);
    } catch {
      setPrediction({
        is_valid_crop_image: false,
        agent_message: "⚠️ Connection error. Please make sure your Django server is running at http://127.0.0.1:8000",
      });
    } finally {
      setLoading(false);
    }
  };

  /* helpers */
  const resetAll = () => { 
    setPreview(null); 
    setSelectedFile(null); 
    setPrediction(null); 
    setSolutionComplete(false); 
    setCameraOn(false); 
  };

  const formatTime = (ts) => new Date(ts).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  const formatDate = (ts) => new Date(ts).toLocaleDateString([], { month: "short", day: "numeric" });

  const copyToClipboard = (text, index = null) => {
    navigator.clipboard.writeText(text);
    if (index !== null) { 
      setCopiedIndex(index); 
      setTimeout(() => setCopiedIndex(null), 2000); 
    } else { 
      setCopied(true); 
      setTimeout(() => setCopied(false), 2000); 
    }
  };

  const downloadSolution = (data, name) => {
    const text = typeof data === "string" ? data : JSON.stringify(data, null, 2);
    const blob = new Blob([text], { type: "text/plain" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url; 
    a.download = `cropguard-${name}.txt`; 
    a.click();
  };

  // Fixed: Format disease name to show full name with crop
  const formatDiseaseName = (disease) => {
    if (!disease) return "Unknown";
    // Replace underscores with spaces and handle Potato___ prefix
    return disease.replace(/___/g, " ").replace(/_/g, " ");
  };

  const hasValidSolution = (s) =>
    s && s.trim() !== "" && !s.includes("not available");

  const groupedHistory = history.reduce((groups, item) => {
    const d = formatDate(item.timestamp);
    groups[d] = groups[d] || [];
    groups[d].push(item);
    return groups;
  }, {});

  /* ─── RENDER ─── */
  return (
    <div className="min-h-screen bg-[#0f0f0f] text-white flex flex-col">

      {/* DeepSeek-style header */}
      <header className="border-b border-white/5 bg-[#1a1a1a]/50 backdrop-blur-xl sticky top-0 z-50">
        <div className="max-w-5xl mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <img 
      src="/CropGuardicon.png"  // Replace with your image path
      alt="CropGuard AI Logo"
      className="w-8 h-8 rounded-lg object-cover flex-shrink-0"
    />
            <h1 className="text-xl font-semibold text-white/90">CropGuard AI</h1>
          </div>
          <div className="flex items-center gap-2 text-sm text-white/40">
            <span className="w-2 h-2 bg-emerald-500 rounded-full animate-pulse" />
            <span>AI Ready • 99.14% accuracy</span>
          </div>
        </div>
      </header>

      {/* Content */}
      <div className="flex-1 max-w-5xl mx-auto px-6 py-8 w-full">
        <div className="space-y-8">

          {/* History Section - ABOVE the upload area */}
          {history.length > 0 && (
            <motion.div
              initial={{ opacity: 0, y: -20 }}
              animate={{ opacity: 1, y: 0 }}
              className="bg-[#1a1a1a] rounded-2xl border border-white/5 overflow-hidden"
            >
              {/* History Header */}
              <div 
                className="flex items-center justify-between p-4 cursor-pointer hover:bg-white/5 transition-colors"
                onClick={() => setShowHistory(!showHistory)}
              >
                <div className="flex items-center gap-2">
                  <FiFolder className="text-emerald-400" />
                  <h3 className="text-white font-medium">Previous Analyses</h3>
                  <span className="text-xs bg-emerald-500/20 px-2 py-0.5 rounded-full text-emerald-400">
                    {history.length}
                  </span>
                </div>
                <button className="text-white/40 hover:text-white/60">
                  {showHistory ? <FiChevronUp /> : <FiChevronDown />}
                </button>
              </div>

              {/* History List */}
              <AnimatePresence>
                {showHistory && (
                  <motion.div
                    initial={{ height: 0 }}
                    animate={{ height: "auto" }}
                    exit={{ height: 0 }}
                    transition={{ duration: 0.3 }}
                    className="overflow-hidden"
                  >
                    <div className="max-h-[600px] overflow-y-auto border-t border-white/5 p-4 space-y-6">
                      {Object.entries(groupedHistory).map(([date, items]) => (
                        <div key={date} className="space-y-3">
                          <div className="sticky top-0 bg-[#1a1a1a] py-2">
                            <span className="text-xs text-white/30 font-mono">{date}</span>
                          </div>
                          {items.map((item) => {
                            const itemIndex = history.findIndex(h => h.timestamp === item.timestamp);
                            const isExpanded = expandedHistory[item.timestamp];
                            return (
                              <motion.div
                                key={item.timestamp}
                                initial={{ opacity: 0, x: -20 }}
                                animate={{ opacity: 1, x: 0 }}
                                className="bg-white/5 rounded-xl overflow-hidden border border-white/5"
                              >
                                {/* Header with image and disease name - clickable */}
                                <div 
                                  className="p-4 cursor-pointer hover:bg-white/5 transition-colors"
                                  onClick={() => setExpandedHistory(p => ({ ...p, [item.timestamp]: !p[item.timestamp] }))}
                                >
                                  <div className="flex gap-3">
                                    <img
                                      src={item.preview}
                                      alt=""
                                      className="w-16 h-16 rounded-lg object-cover ring-2 ring-white/5"
                                    />
                                    <div className="flex-1">
                                      <div className="flex items-center justify-between flex-wrap gap-2">
                                        <h4 className="text-white font-semibold text-lg">
                                          {item.display_name || formatDiseaseName(item.disease) || "Unknown"}
                                        </h4>
                                        <span className="text-emerald-400 font-mono text-sm">
                                          {item.agent_message ? 'N/A' : item.is_valid_crop_image ? `${item.confidence?.toFixed(1)}%` : "N/A"}
                                        </span>
                                      </div>
                                      <div className="flex items-center gap-2 mt-2">
                                        <FiClock className="w-3 h-3 text-white/30" />
                                        <span className="text-white/30 text-xs">{formatTime(item.timestamp)}</span>
                                      </div>
                                    </div>
                                    <div className="text-white/25 self-center">
                                      {isExpanded ? <FiChevronUp /> : <FiChevronDown />}
                                    </div>
                                  </div>
                                </div>

                                {/* Expanded content */}
                                {isExpanded && (
                                  <div className="px-4 pb-4 pt-0">
                                    {item.agent_message ? (
                                      <div className="bg-black/20 rounded-lg p-3 border border-white/5 mt-2">
                                        <p className="text-white/90 text-sm whitespace-pre-line leading-relaxed">
                                          {item.agent_message}
                                        </p>
                                      </div>
                                    ) : hasValidSolution(item.solution) && (
                                      <div className="bg-black/20 rounded-lg p-3 border border-white/5 mt-2">
                                        <p className="text-white/90 text-sm whitespace-pre-line leading-relaxed">
                                          {item.solution}
                                        </p>
                                      </div>
                                    )}
                                    <div className="flex items-center justify-end gap-2 pt-3 border-t border-white/5 mt-3">
                                      <button
                                        onClick={() => copyToClipboard(item.agent_message || item.solution, itemIndex)}
                                        className="p-2 hover:bg-white/5 rounded-lg transition-colors text-white/40 hover:text-white/60"
                                      >
                                        {copiedIndex === itemIndex ? 
                                          <FiCheckCircle className="w-4 h-4 text-emerald-400" /> : 
                                          <FiCopy className="w-4 h-4" />
                                        }
                                      </button>
                                      <button
                                        onClick={() => downloadSolution(item.agent_message || item.solution, item.disease || "result")}
                                        className="p-2 hover:bg-white/5 rounded-lg transition-colors text-white/40 hover:text-white/60"
                                      >
                                        <FiDownload className="w-4 h-4" />
                                      </button>
                                      <button
                                        onClick={() => setHistory(p => p.filter((_, i) => i !== itemIndex))}
                                        className="p-2 hover:bg-white/5 rounded-lg transition-colors text-red-400/40 hover:text-red-400"
                                      >
                                        <FiTrash2 className="w-4 h-4" />
                                      </button>
                                    </div>
                                  </div>
                                )}
                              </motion.div>
                            );
                          })}
                        </div>
                      ))}
                      
                      {/* Clear all button */}
                      {history.length > 1 && (
                        <div className="pt-2 flex justify-end">
                          <button
                            onClick={() => setHistory([])}
                            className="text-xs text-white/30 hover:text-white/50 transition-colors flex items-center gap-1"
                          >
                            <FiTrash2 className="w-3 h-3" />
                            Clear all history
                          </button>
                        </div>
                      )}
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </motion.div>
          )}

          {/* Upload/Camera Options - BELOW history */}
          <div className="space-y-4">

            {/* Upload Area */}
            {!preview && !loading && !prediction && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="bg-[#1a1a1a] rounded-2xl border border-white/5 p-8"
              >
                <form onSubmit={handleSubmit} className="space-y-6">
                  {!cameraOn ? (
                    <div 
                      className="text-center space-y-6"
                      onDragOver={(e) => { e.preventDefault(); setDrag(true); }}
                      onDragLeave={() => setDrag(false)}
                      onDrop={handleDrop}
                    >
                      <div className={`w-20 h-20 mx-auto rounded-2xl flex items-center justify-center transition-all ${drag ? 'bg-emerald-500/20 border-emerald-500/40' : 'bg-gradient-to-br from-emerald-500/10 to-teal-500/10 border border-white/5'}`}>
                        <FiUploadCloud className={`w-10 h-10 ${drag ? 'text-emerald-400' : 'text-white/20'}`} />
                      </div>
                      
                      <div>
                        <p className="text-white/60 mb-2">Upload or capture a crop leaf image for disease analysis</p>
                        <p className="text-sm text-white/30">Supports JPG, PNG, WEBP • Max 10MB • 14 crops supported</p>
                      </div>

                      <div className="flex items-center justify-center gap-4">
                        <button
                          type="button"
                          onClick={() => setCameraOn(true)}
                          className="px-6 py-3 bg-white/5 hover:bg-white/10 rounded-xl text-white/80 transition-colors flex items-center gap-2"
                        >
                          <FiCamera className="w-4 h-4" />
                          Use Camera
                        </button>

                        <button
                          type="button"
                          onClick={() => fileInputRef.current.click()}
                          className="px-6 py-3 bg-emerald-500 hover:bg-emerald-600 rounded-xl text-white transition-colors flex items-center gap-2 cursor-pointer"
                        >
                          <FiUploadCloud className="w-4 h-4" />
                          Browse Files
                        </button>
                        <input ref={fileInputRef} type="file" accept="image/*" onChange={handleFileChange} className="hidden" />
                      </div>

                      {/* Supported crops */}
                      <div className="pt-6 border-t border-white/5">
                        <p className="text-xs text-white/20 uppercase tracking-wider mb-3">Supported Crops</p>
                        <div className="flex flex-wrap gap-2 justify-center">
                          {["Apple","Blueberry","Cherry","Corn","Grape","Orange","Peach","Bell Pepper","Potato","Raspberry","Soybean","Squash","Strawberry","Tomato"].map(c => (
                            <span key={c} className="text-xs bg-white/5 text-white/35 px-3 py-1.5 rounded-full">{c}</span>
                          ))}
                        </div>
                      </div>
                    </div>
                  ) : (
                    <div className="space-y-4">
                      <div className="relative">
                        <Webcam
                          ref={webcamRef}
                          screenshotFormat="image/jpeg"
                          screenshotQuality={1}
                          mirrored={false}
                          videoConstraints={videoConstraints}
                          className="w-full rounded-xl border border-white/5"
                        />
                        <div className="absolute top-3 left-3 flex items-center gap-2 bg-black/50 backdrop-blur-sm px-3 py-1.5 rounded-full">
                          <span className="w-2 h-2 bg-red-500 rounded-full animate-pulse" />
                          <span className="text-xs text-white/80">LIVE</span>
                        </div>
                      </div>

                      <div className="flex items-center justify-center gap-3">
                        <button
                          type="button"
                          onClick={capturePhoto}
                          className="px-6 py-2.5 bg-emerald-500 hover:bg-emerald-600 rounded-lg text-white transition-colors"
                        >
                          Capture Photo
                        </button>
                        <button
                          type="button"
                          onClick={() => setCameraOn(false)}
                          className="px-6 py-2.5 bg-white/5 hover:bg-white/10 rounded-lg text-white/80 transition-colors"
                        >
                          Cancel
                        </button>
                      </div>
                    </div>
                  )}
                </form>
              </motion.div>
            )}

            {/* Current Chat Area */}
            <div className="space-y-6">

              {/* User Message - Uploaded Image */}
              <AnimatePresence mode="wait">
                {preview && (
                  <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: -20 }}
                    className="flex justify-end"
                  >
                    <div className="max-w-[70%] bg-[#1a1a1a] rounded-2xl rounded-tr-sm p-3 border border-white/5">
                      <div className="relative group">
                        <img
                          src={preview}
                          alt="Upload"
                          className="max-h-64 rounded-lg object-contain"
                        />
                        <button
                          onClick={resetAll}
                          className="absolute top-2 right-2 bg-red-500/80 hover:bg-red-600 text-white p-1.5 rounded-lg opacity-0 group-hover:opacity-100 transition-opacity"
                        >
                          <FiX className="w-4 h-4" />
                        </button>
                      </div>
                      <p className="text-xs text-white/40 mt-2">
                        {selectedFile?.name || "Captured image"}
                      </p>
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>

              {/* AI Response - Current Prediction */}
              <AnimatePresence mode="wait">
                {loading ? (
                  <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0 }}
                    className="bg-[#1a1a1a] rounded-2xl rounded-tl-sm p-6 border border-white/5 max-w-[80%]"
                  >
                    <div className="flex items-center gap-3 mb-4">
                      <div className="w-8 h-8 bg-emerald-500/20 rounded-full flex items-center justify-center">
                        <FiCpu className="w-4 h-4 text-emerald-400" />
                      </div>
                      <span className="text-sm text-white/40">AI is analyzing...</span>
                    </div>
                    
                    {/* Progress bar */}
                    <div className="h-1 bg-white/5 rounded-full overflow-hidden mb-4">
                      <motion.div
                        className="h-full bg-gradient-to-r from-emerald-500 to-teal-500"
                        initial={{ width: 0 }}
                        animate={{ width: `${scanningProgress}%` }}
                        transition={{ duration: 0.5 }}
                      />
                    </div>
                    
                    <LoadingSkeleton />
                  </motion.div>
                ) : prediction ? (
                  <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0 }}
                    className="bg-[#1a1a1a] rounded-2xl rounded-tl-sm p-6 border border-white/5 max-w-[90%]"
                  >
                    {/* AI Avatar */}
                    <div className="flex items-center gap-3 mb-4">
                      <div className="w-8 h-8 bg-emerald-500/20 rounded-full flex items-center justify-center">
                        <FiCpu className="w-4 h-4 text-emerald-400" />
                      </div>
                      <span className="text-sm text-white/40">CropGuard AI</span>
                    </div>

                    {/* Not a valid crop image */}
                    {prediction.agent_message && !prediction.is_valid_crop_image ? (
                      <AnimatedText 
                        text={prediction.agent_message} 
                        speed={15} 
                        onComplete={() => setSolutionComplete(true)} 
                      />
                    ) : (
                      /* Valid prediction - show full disease name and solution */
                      <>
                        <h2 className="text-2xl font-semibold text-white mb-4">
                          {formatDiseaseName(prediction.disease)}
                        </h2>

                        {/* Solution with animated text streaming */}
                        {hasValidSolution(prediction.solution) && (
                          <div className="space-y-4">
                            <div className="prose prose-invert max-w-none">
                              <AnimatedText 
                                text={prediction.solution}
                                speed={15}
                                onComplete={() => setSolutionComplete(true)}
                              />
                            </div>

                            {/* Action Buttons */}
                            {solutionComplete && (
                              <motion.div
                                initial={{ opacity: 0 }}
                                animate={{ opacity: 1 }}
                                transition={{ delay: 0.3 }}
                                className="flex items-center gap-2 pt-4 border-t border-white/5"
                              >
                                <button
                                  onClick={() => copyToClipboard(prediction.solution)}
                                  className="p-2 hover:bg-white/5 rounded-lg transition-colors text-white/40 hover:text-white/60"
                                >
                                  {copied ? <FiCheckCircle className="w-4 h-4 text-emerald-400" /> : <FiCopy className="w-4 h-4" />}
                                </button>
                                <button
                                  onClick={() => downloadSolution(prediction.solution, prediction.disease)}
                                  className="p-2 hover:bg-white/5 rounded-lg transition-colors text-white/40 hover:text-white/60"
                                >
                                  <FiDownload className="w-4 h-4" />
                                </button>
                                <button
                                  onClick={() => window.open(`https://twitter.com/intent/tweet?text=${encodeURIComponent(prediction.solution)}`)}
                                  className="p-2 hover:bg-white/5 rounded-lg transition-colors text-white/40 hover:text-white/60"
                                >
                                  <FiShare2 className="w-4 h-4" />
                                </button>
                              </motion.div>
                            )}
                          </div>
                        )}
                      </>
                    )}
                  </motion.div>
                ) : null}
              </AnimatePresence>
            </div>

            {/* Analyze Button */}
            {preview && !loading && !prediction && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="flex justify-center"
              >
                <button
                  onClick={handleSubmit}
                  className="px-8 py-3 bg-gradient-to-r from-emerald-500 to-teal-500 hover:from-emerald-600 hover:to-teal-600 rounded-xl text-white font-medium transition-all transform hover:scale-105 flex items-center gap-2"
                >
                  <FiCpu className="w-5 h-5" />
                  Analyze with AI
                </button>
              </motion.div>
            )}

            {/* New Analysis Button */}
            {prediction && solutionComplete && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="flex justify-center"
              >
                <button
                  onClick={resetAll}
                  className="px-6 py-2.5 bg-white/5 hover:bg-white/10 rounded-lg text-white/80 transition-colors flex items-center gap-2"
                >
                  <FiMaximize2 className="w-4 h-4" />
                  New Analysis
                </button>
              </motion.div>
            )}

          </div>

        </div>
      </div>

      {/* Footer */}
<footer className="border-t border-white/5 mt-12 py-4">
  <div className="max-w-5xl mx-auto px-6 text-center text-sm text-white/20">
    {new Date().getFullYear()} © CropGuard AI. All Rights Reserved by Group-3 Members.
  </div>
</footer>
    </div>
  );
};

export default UploadPredict;

