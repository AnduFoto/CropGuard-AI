import React, { useEffect, useState } from "react";
import axios from "axios";
import { motion, AnimatePresence } from "framer-motion";
import {
  FiStar,
  FiTrash2,
  FiClock,
  FiCpu,
  FiImage,
  FiChevronDown,
  FiChevronUp,
  FiCalendar,
  FiCheckCircle,
  FiAlertTriangle
} from "react-icons/fi";

const HistoryPanel = () => {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [expandedId, setExpandedId] = useState(null);
  const [filter, setFilter] = useState("all");
  const [deleteModal, setDeleteModal] = useState({
    isOpen: false,
    itemId: null,
    itemName: ""
  });

  const fetchHistory = async () => {
    try {
      setLoading(true);
      const res = await axios.get("http://127.0.0.1:8000/api/history/");
      setHistory(res.data);
    } catch (err) {
      console.error("Error fetching history:", err);
    } finally {
      setLoading(false);
    }
  };

  const toggleImportant = async (id) => {
    try {
      await axios.patch(`http://127.0.0.1:8000/api/history/${id}/toggle-important/`);
      fetchHistory();
    } catch (err) {
      console.error("Error toggling important:", err);
    }
  };

  const deletePrediction = async (id) => {
    try {
      await axios.delete(`http://127.0.0.1:8000/api/history/${id}/delete/`);
      setDeleteModal({ isOpen: false, itemId: null, itemName: "" });
      fetchHistory();
    } catch (err) {
      console.error("Error deleting prediction:", err);
    }
  };

  const openDeleteModal = (id, diseaseName) => {
    setDeleteModal({
      isOpen: true,
      itemId: id,
      itemName: formatDiseaseName(diseaseName)
    });
  };

  const closeDeleteModal = () => {
    setDeleteModal({ isOpen: false, itemId: null, itemName: "" });
  };

  useEffect(() => {
    fetchHistory();
  }, []);

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString([], { month: 'short', day: 'numeric', year: 'numeric' });
  };

  const formatTime = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  const formatDiseaseName = (disease) => {
    return disease ? disease.replace("Potato___", "").replaceAll("_", " ") : "";
  };

  // Format confidence properly (convert from decimal to percentage)
  const formatConfidence = (confidence) => {
    if (confidence === undefined || confidence === null) return "0.0";
    
    // If confidence is already a percentage (like 99.99), use as is
    // If confidence is a decimal (like 0.9998), multiply by 100
    const num = parseFloat(confidence);
    if (num > 1) {
      // Already a percentage
      return num.toFixed(1);
    } else {
      // Convert from decimal to percentage
      return (num * 100).toFixed(1);
    }
  };

  // Get the raw confidence value for the progress bar width
  const getConfidenceWidth = (confidence) => {
    if (confidence === undefined || confidence === null) return 0;
    
    const num = parseFloat(confidence);
    if (num > 1) {
      // Already a percentage, use directly for width
      return Math.min(num, 100);
    } else {
      // Convert from decimal to percentage
      return Math.min(num * 100, 100);
    }
  };

  // Filter history based on selected filter
  const filteredHistory = history.filter(item => {
    if (filter === "important") return item.important;
    if (filter === "today") {
      const today = new Date().toDateString();
      const itemDate = new Date(item.created_at).toDateString();
      return today === itemDate;
    }
    return true;
  });

  // Group by date
  const groupedHistory = filteredHistory.reduce((groups, item) => {
    const date = formatDate(item.created_at);
    if (!groups[date]) {
      groups[date] = [];
    }
    groups[date].push(item);
    return groups;
  }, {});

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-center">
          <motion.div
            animate={{ rotate: 360 }}
            transition={{ duration: 2, repeat: Infinity, ease: "linear" }}
            className="w-12 h-12 border-2 border-emerald-500/30 border-t-emerald-500 rounded-full mx-auto mb-4"
          />
          <p className="text-white/40">Loading history...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6 relative">
      {/* Delete Confirmation Modal */}
      <AnimatePresence>
        {deleteModal.isOpen && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 bg-black/80 backdrop-blur-sm flex items-center justify-center z-[60]"
            onClick={closeDeleteModal}
          >
            <motion.div
              initial={{ scale: 0.9, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0.9, opacity: 0 }}
              className="bg-[#1a1a1a] rounded-2xl border border-white/5 p-6 max-w-md w-full mx-4"
              onClick={(e) => e.stopPropagation()}
            >
              <div className="flex items-center gap-3 mb-4">
                <div className="w-10 h-10 bg-red-500/20 rounded-full flex items-center justify-center">
                  <FiAlertTriangle className="w-5 h-5 text-red-400" />
                </div>
                <h3 className="text-xl font-semibold text-white">Delete Analysis</h3>
              </div>
              
              <div className="space-y-4">
                <p className="text-white/60">
                  Are you sure you want to delete this analysis for{' '}
                  <span className="text-white font-medium">{deleteModal.itemName}</span>?
                </p>
                <p className="text-sm text-white/40">
                  This action cannot be undone. The image and all associated data will be permanently removed.
                </p>

                <div className="space-y-2 pt-4">
                  <button
                    onClick={() => deletePrediction(deleteModal.itemId)}
                    className="w-full px-4 py-3 bg-red-500/20 hover:bg-red-500/30 border border-red-500/30 rounded-xl text-red-400 transition-colors flex items-center justify-center gap-2"
                  >
                    <FiTrash2 className="w-4 h-4" />
                    Delete Permanently
                  </button>
                  
                  <button
                    onClick={closeDeleteModal}
                    className="w-full px-4 py-3 bg-white/5 hover:bg-white/10 rounded-xl text-white/60 transition-colors"
                  >
                    Cancel
                  </button>
                </div>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Header with filters */}
      <div className="flex items-center justify-between">
        <h2 className="text-xl font-semibold text-white">Analysis History</h2>
        
        {/* Filter buttons */}
        <div className="flex items-center gap-2 bg-[#1a1a1a] rounded-lg p-1 border border-white/5">
          <button
            onClick={() => setFilter("all")}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
              filter === "all" 
                ? "bg-emerald-500 text-white" 
                : "text-white/40 hover:text-white/60"
            }`}
          >
            All
          </button>
          <button
            onClick={() => setFilter("important")}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-all flex items-center gap-1 ${
              filter === "important" 
                ? "bg-emerald-500 text-white" 
                : "text-white/40 hover:text-white/60"
            }`}
          >
            <FiStar className="w-4 h-4" />
            Important
          </button>
          <button
            onClick={() => setFilter("today")}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
              filter === "today" 
                ? "bg-emerald-500 text-white" 
                : "text-white/40 hover:text-white/60"
            }`}
          >
            Today
          </button>
        </div>
      </div>

      {/* History list */}
      {filteredHistory.length === 0 ? (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          className="bg-[#1a1a1a] rounded-2xl border border-white/5 p-12 text-center"
        >
          <FiImage className="w-16 h-16 text-white/10 mx-auto mb-4" />
          <p className="text-white/20 text-lg">No history found</p>
          <p className="text-white/10 text-sm mt-2">
            {filter === "all" ? "Upload an image to get started" : 
             filter === "important" ? "No important items marked yet" :
             "No analyses from today"}
          </p>
        </motion.div>
      ) : (
        <div className="space-y-8">
          {Object.entries(groupedHistory).map(([date, items]) => (
            <motion.div
              key={date}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              className="space-y-3"
            >
              {/* Date header */}
              <div className="sticky top-0 bg-[#0f0f0f] py-2 z-10">
                <div className="flex items-center gap-2">
                  <FiCalendar className="text-emerald-400 w-4 h-4" />
                  <span className="text-sm font-mono text-white/30">{date}</span>
                  <span className="text-xs bg-white/5 px-2 py-0.5 rounded-full text-white/40">
                    {items.length} {items.length === 1 ? 'item' : 'items'}
                  </span>
                </div>
              </div>

              {/* Items for this date */}
              <div className="space-y-3">
                {items.map((item) => (
                  <motion.div
                    key={item.id}
                    layout
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    whileHover={{ scale: 1.01 }}
                    className={`bg-[#1a1a1a] rounded-xl border ${
                      item.important ? 'border-emerald-500/30 bg-emerald-500/5' : 'border-white/5'
                    } overflow-hidden group`}
                  >
                    {/* Main content */}
                    <div className="p-4">
                      <div className="flex gap-4">
                        {/* Image */}
                        <div className="relative flex-shrink-0">
                          <img
                            src={`http://127.0.0.1:8000${item.image}`}
                            alt={item.disease}
                            className="w-24 h-24 rounded-lg object-cover ring-2 ring-white/5"
                          />
                          {item.important && (
                            <div className="absolute -top-2 -right-2 w-6 h-6 bg-emerald-500 rounded-full flex items-center justify-center">
                              <FiStar className="w-3 h-3 text-white" />
                            </div>
                          )}
                        </div>

                        {/* Details */}
                        <div className="flex-1">
                          <div className="flex items-start justify-between">
                            <div>
                              <h3 className="text-white font-semibold text-lg">
                                {formatDiseaseName(item.disease)}
                              </h3>
                              <div className="flex items-center gap-3 mt-1">
                                {/* Confidence bar - FIXED: Using proper width calculation */}
                                <div className="flex items-center gap-2">
                                  <div className="w-24 h-1.5 bg-white/5 rounded-full overflow-hidden">
                                    <motion.div
                                      initial={{ width: 0 }}
                                      animate={{ width: `${getConfidenceWidth(item.confidence)}%` }}
                                      transition={{ duration: 1, delay: 0.2 }}
                                      className="h-full bg-gradient-to-r from-emerald-500 to-teal-500"
                                    />
                                  </div>
                                  <span className="text-sm text-emerald-400">
                                    {formatConfidence(item.confidence)}%
                                  </span>
                                </div>
                                
                                {/* Time */}
                                <div className="flex items-center gap-1 text-white/30 text-sm">
                                  <FiClock className="w-3 h-3" />
                                  <span>{formatTime(item.created_at)}</span>
                                </div>
                              </div>
                            </div>
                          </div>

                          {/* Expandable solution */}
                          <div className="mt-3">
                            <button
                              onClick={() => setExpandedId(expandedId === item.id ? null : item.id)}
                              className="flex items-center gap-1 text-sm text-white/40 hover:text-white/60 transition-colors"
                            >
                              <FiCpu className="w-4 h-4" />
                              <span>View AI Diagnosis</span>
                              {expandedId === item.id ? 
                                <FiChevronUp className="w-4 h-4" /> : 
                                <FiChevronDown className="w-4 h-4" />
                              }
                            </button>
                            
                            <AnimatePresence>
                              {expandedId === item.id && (
                                <motion.div
                                  initial={{ height: 0, opacity: 0 }}
                                  animate={{ height: "auto", opacity: 1 }}
                                  exit={{ height: 0, opacity: 0 }}
                                  transition={{ duration: 0.3 }}
                                  className="overflow-hidden"
                                >
                                  <div className="mt-3 bg-black/20 rounded-lg p-3 border border-white/5">
                                    <p className="text-white/80 text-sm whitespace-pre-line leading-relaxed">
                                      {item.solution || "No solution available."}
                                    </p>
                                  </div>
                                </motion.div>
                              )}
                            </AnimatePresence>
                          </div>
                        </div>
                      </div>
                    </div>

                    {/* Action buttons */}
                    <div className="flex items-center justify-end gap-2 px-4 py-3 bg-black/20 border-t border-white/5">
                      <button
                        onClick={() => toggleImportant(item.id)}
                        className={`p-2 rounded-lg transition-all flex items-center gap-2 ${
                          item.important 
                            ? 'text-emerald-400 hover:text-emerald-300' 
                            : 'text-white/40 hover:text-white/60'
                        }`}
                      >
                        {item.important ? (
                          <>
                            <FiCheckCircle className="w-4 h-4" />
                            <span className="text-sm">Marked Important</span>
                          </>
                        ) : (
                          <>
                            <FiStar className="w-4 h-4" />
                            <span className="text-sm">Mark Important</span>
                          </>
                        )}
                      </button>
                      
                      <button
                        onClick={() => openDeleteModal(item.id, item.disease)}
                        className="p-2 rounded-lg text-red-400/40 hover:text-red-400 transition-colors flex items-center gap-2"
                      >
                        <FiTrash2 className="w-4 h-4" />
                        <span className="text-sm">Delete</span>
                      </button>
                    </div>
                  </motion.div>
                ))}
              </div>
            </motion.div>
          ))}
        </div>
      )}
    </div>
  );
};

export default HistoryPanel;

