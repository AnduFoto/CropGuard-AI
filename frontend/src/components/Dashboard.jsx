import React, { useState, useEffect } from "react";
import axios from "axios";
import { 
  FiCpu, 
  FiClock, 
  FiHome, 
  FiList, 
  FiMenu, 
  FiX,
  FiCalendar,
  FiChevronRight,
  FiTrash2,
  FiFolder
} from "react-icons/fi";
import { motion, AnimatePresence } from "framer-motion";

const Dashboard = ({ children }) => {
  const [activeTab, setActiveTab] = useState("check");
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [historyDates, setHistoryDates] = useState([]);
  const [selectedDate, setSelectedDate] = useState(null);
  const [historyItems, setHistoryItems] = useState([]);
  const [loading, setLoading] = useState(false);
  const [showManageModal, setShowManageModal] = useState(false);

  // Fetch history dates on component mount and when history tab is active
  useEffect(() => {
    if (activeTab === "history") {
      fetchHistoryDates();
    }
  }, [activeTab]);

  const fetchHistoryDates = async () => {
    try {
      setLoading(true);
      const res = await axios.get("http://127.0.0.1:8000/api/history/");
      
      // Extract unique dates and group by date
      const dates = res.data.reduce((acc, item) => {
        const date = new Date(item.created_at).toLocaleDateString();
        if (!acc[date]) {
          acc[date] = {
            date,
            count: 0,
            items: []
          };
        }
        acc[date].count += 1;
        acc[date].items.push(item);
        return acc;
      }, {});

      // Convert to array and sort by date (newest first)
      const sortedDates = Object.values(dates).sort((a, b) => 
        new Date(b.date) - new Date(a.date)
      );

      setHistoryDates(sortedDates);
      
      // If we have dates and no selected date, select the first one
      if (sortedDates.length > 0 && !selectedDate) {
        setSelectedDate(sortedDates[0].date);
        setHistoryItems(sortedDates[0].items);
      }
    } catch (err) {
      console.error("Error fetching history:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleDateSelect = (date, items) => {
    setSelectedDate(date);
    setHistoryItems(items);
  };

  const formatDisplayDate = (dateString) => {
    const date = new Date(dateString);
    const today = new Date();
    const yesterday = new Date(today);
    yesterday.setDate(yesterday.getDate() - 1);

    if (date.toDateString() === today.toDateString()) {
      return "Today";
    } else if (date.toDateString() === yesterday.toDateString()) {
      return "Yesterday";
    } else {
      return date.toLocaleDateString('en-US', { 
        month: 'short', 
        day: 'numeric',
        year: 'numeric'
      });
    }
  };

  const deleteHistoryItem = async (id) => {
    try {
      await axios.delete(`http://127.0.0.1:8000/api/history/${id}/delete/`);
      // Refresh dates after deletion
      fetchHistoryDates();
    } catch (err) {
      console.error("Error deleting history item:", err);
    }
  };

  const clearAllHistory = async () => {
    if (window.confirm('Are you sure you want to delete all history?')) {
      for (const item of historyItems) {
        await deleteHistoryItem(item.id);
      }
      setShowManageModal(false);
    }
  };

  return (
    <div className="h-screen bg-[#0f0f0f] text-white flex overflow-hidden">
      
      {/* Sidebar - Independently scrollable */}
      <motion.div 
        initial={{ width: sidebarOpen ? 320 : 80 }}
        animate={{ width: sidebarOpen ? 320 : 80 }}
        transition={{ duration: 0.3 }}
        className="bg-[#1a1a1a] border-r border-white/5 flex flex-col relative h-full"
      >
        {/* Toggle Button - Fixed position relative to sidebar */}
        <button
          onClick={() => setSidebarOpen(!sidebarOpen)}
          className="absolute -right-3 top-6 w-6 h-6 bg-[#1a1a1a] border border-white/5 rounded-full flex items-center justify-center text-white/40 hover:text-white/60 z-10"
        >
          {sidebarOpen ? <FiX className="w-3 h-3" /> : <FiMenu className="w-3 h-3" />}
        </button>

{/* Logo Section - Fixed at top */}
<div className="flex-shrink-0 px-4 py-6 border-b border-white/5">
  <div className="flex items-center gap-3">
    {/* Your custom logo image */}
    <img 
      src="/CropGuardicon.png" 
      alt="CropGuard AI Logo"
      className="w-16 h-16 rounded-lg object-cover flex-shrink-0"
    />
    <AnimatePresence>
      {sidebarOpen && (
        <motion.h1
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          className="text-xl font-semibold text-white/90 whitespace-nowrap"
        >
          CropGuard AI
        </motion.h1>
      )}
    </AnimatePresence>
  </div>
</div>

        {/* Navigation - Fixed below logo */}
        <div className="flex-shrink-0 px-3 py-4 border-b border-white/5">
          <nav className="space-y-2">
            <motion.button
              whileHover={{ x: 4 }}
              whileTap={{ scale: 0.98 }}
              className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl transition-all ${
                activeTab === "check" 
                  ? "bg-gradient-to-r from-emerald-500/20 to-teal-500/20 border border-emerald-500/30" 
                  : "hover:bg-white/5 text-white/60 hover:text-white/80"
              }`}
              onClick={() => setActiveTab("check")}
            >
              <FiHome className={`w-5 h-5 ${activeTab === "check" ? "text-emerald-400" : ""}`} />
              <AnimatePresence>
                {sidebarOpen && (
                  <motion.span
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    exit={{ opacity: 0 }}
                    className="text-sm font-medium whitespace-nowrap"
                  >
                    Check Disease
                  </motion.span>
                )}
              </AnimatePresence>
              
              {activeTab === "check" && sidebarOpen && (
                <motion.div
                  layoutId="activeIndicator"
                  className="ml-auto w-1.5 h-1.5 bg-emerald-400 rounded-full"
                />
              )}
            </motion.button>

            <motion.button
              whileHover={{ x: 4 }}
              whileTap={{ scale: 0.98 }}
              className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl transition-all ${
                activeTab === "history" 
                  ? "bg-gradient-to-r from-emerald-500/20 to-teal-500/20 border border-emerald-500/30" 
                  : "hover:bg-white/5 text-white/60 hover:text-white/80"
              }`}
              onClick={() => {
                setActiveTab("history");
                fetchHistoryDates();
              }}
            >
              <FiList className={`w-5 h-5 ${activeTab === "history" ? "text-emerald-400" : ""}`} />
              <AnimatePresence>
                {sidebarOpen && (
                  <motion.span
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    exit={{ opacity: 0 }}
                    className="text-sm font-medium whitespace-nowrap"
                  >
                    History
                  </motion.span>
                )}
              </AnimatePresence>
              
              {activeTab === "history" && sidebarOpen && (
                <motion.div
                  layoutId="activeIndicator"
                  className="ml-auto w-1.5 h-1.5 bg-emerald-400 rounded-full"
                />
              )}
            </motion.button>
          </nav>
        </div>

        {/* Scrollable History Dates Section */}
        {sidebarOpen && activeTab === "history" && (
          <div className="flex-1 flex flex-col min-h-0">
            {/* Header - Fixed */}
            <div className="flex-shrink-0 px-4 py-3 flex items-center justify-between border-b border-white/5">
              <div className="flex items-center gap-2">
                <FiFolder className="text-emerald-400 w-4 h-4" />
                <span className="text-sm font-medium text-white/80">History by Date</span>
              </div>
              <button
                onClick={() => setShowManageModal(true)}
                className="p-1.5 hover:bg-white/5 rounded-lg transition-colors text-white/40 hover:text-white/60"
              >
                <FiTrash2 className="w-4 h-4" />
              </button>
            </div>

            {/* Scrollable Dates List */}
            <div className="flex-1 overflow-y-auto px-3 py-2 space-y-1 custom-scrollbar">
              {loading ? (
                <div className="text-center py-4">
                  <motion.div
                    animate={{ rotate: 360 }}
                    transition={{ duration: 1, repeat: Infinity }}
                    className="w-5 h-5 border-2 border-emerald-500/30 border-t-emerald-500 rounded-full mx-auto"
                  />
                </div>
              ) : historyDates.length > 0 ? (
                historyDates.map((dateGroup) => (
                  <motion.button
                    key={dateGroup.date}
                    whileHover={{ x: 4 }}
                    whileTap={{ scale: 0.98 }}
                    onClick={() => handleDateSelect(dateGroup.date, dateGroup.items)}
                    className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg transition-all ${
                      selectedDate === dateGroup.date
                        ? "bg-emerald-500/20 border border-emerald-500/30"
                        : "hover:bg-white/5"
                    }`}
                  >
                    <FiCalendar className={`w-4 h-4 flex-shrink-0 ${
                      selectedDate === dateGroup.date ? "text-emerald-400" : "text-white/30"
                    }`} />
                    <div className="flex-1 text-left min-w-0">
                      <p className={`text-sm truncate ${
                        selectedDate === dateGroup.date ? "text-white" : "text-white/60"
                      }`}>
                        {formatDisplayDate(dateGroup.date)}
                      </p>
                      <p className="text-xs text-white/30">
                        {dateGroup.count} {dateGroup.count === 1 ? 'analysis' : 'analyses'}
                      </p>
                    </div>
                    <FiChevronRight className={`w-3 h-3 flex-shrink-0 ${
                      selectedDate === dateGroup.date ? "text-emerald-400" : "text-white/20"
                    }`} />
                  </motion.button>
                ))
              ) : (
                <div className="text-center py-4">
                  <p className="text-white/30 text-sm">No history yet</p>
                </div>
              )}
            </div>
          </div>
        )}

        {/* Footer Status - Fixed at bottom */}
        {sidebarOpen && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="flex-shrink-0 px-4 py-4 border-t border-white/5"
          >
            <div className="flex items-center gap-2 text-xs text-white/30">
              <span className="w-2 h-2 bg-emerald-500 rounded-full animate-pulse" />
              <span>AI Ready</span>
            </div>
          </motion.div>
        )}
      </motion.div>

      {/* Main Content Area - Independently scrollable */}
      <main className="flex-1 bg-[#0f0f0f] overflow-y-auto h-full custom-scrollbar">
        {/* Header - Sticky within main content */}
        <header className="sticky top-0 bg-[#1a1a1a]/50 backdrop-blur-xl border-b border-white/5 z-40">
          <div className="px-6 py-4 flex items-center justify-between">
            <div className="flex items-center gap-3">
              <h2 className="text-lg font-medium text-white/90">
                {activeTab === "check" 
                  ? "Disease Detection" 
                  : selectedDate 
                    ? `History - ${formatDisplayDate(selectedDate)}` 
                    : "Analysis History"
                }
              </h2>
              {activeTab === "history" && selectedDate && (
                <span className="text-xs bg-white/5 px-2 py-1 rounded-full text-white/40">
                  {historyItems.length} items
                </span>
              )}
            </div>
            
            {/* Status Badge */}
            <div className="flex items-center gap-3">
              <div className="flex items-center gap-2 text-sm text-white/40">
                <FiClock className="w-4 h-4" />
                <span>{new Date().toLocaleTimeString()}</span>
              </div>
              <div className="w-8 h-8 bg-emerald-500/20 rounded-full flex items-center justify-center">
                <FiCpu className="w-4 h-4 text-emerald-400" />
              </div>
            </div>
          </div>
        </header>

        {/* Content - Scrolls with main area */}
        <div className="p-6">
          <AnimatePresence mode="wait">
            <motion.div
              key={activeTab + (selectedDate || '')}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              transition={{ duration: 0.3 }}
            >
              {activeTab === "check" && children.check}
              {activeTab === "history" && (
                React.cloneElement(children.history, { 
                  items: historyItems,
                  selectedDate,
                  onDelete: fetchHistoryDates
                })
              )}
            </motion.div>
          </AnimatePresence>
        </div>
      </main>

      {/* Manage History Modal */}
      <AnimatePresence>
        {showManageModal && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 bg-black/80 backdrop-blur-sm flex items-center justify-center z-50"
            onClick={() => setShowManageModal(false)}
          >
            <motion.div
              initial={{ scale: 0.9, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0.9, opacity: 0 }}
              className="bg-[#1a1a1a] rounded-2xl border border-white/5 p-6 max-w-md w-full mx-4"
              onClick={(e) => e.stopPropagation()}
            >
              <h3 className="text-xl font-semibold text-white mb-4">Manage History</h3>
              
              <div className="space-y-4">
                <div className="bg-white/5 rounded-lg p-4">
                  <p className="text-white/80 text-sm mb-2">History Summary</p>
                  <div className="space-y-2">
                    <div className="flex justify-between text-sm">
                      <span className="text-white/40">Total Dates:</span>
                      <span className="text-white">{historyDates.length}</span>
                    </div>
                    <div className="flex justify-between text-sm">
                      <span className="text-white/40">Total Items:</span>
                      <span className="text-white">
                        {historyDates.reduce((acc, date) => acc + date.count, 0)}
                      </span>
                    </div>
                  </div>
                </div>

                <div className="space-y-2">
                  <button
                    onClick={clearAllHistory}
                    className="w-full px-4 py-3 bg-red-500/20 hover:bg-red-500/30 border border-red-500/30 rounded-xl text-red-400 transition-colors flex items-center justify-center gap-2"
                  >
                    <FiTrash2 className="w-4 h-4" />
                    Delete All History
                  </button>
                  
                  <button
                    onClick={() => setShowManageModal(false)}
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

      {/* Custom Scrollbar Styles */}
      <style jsx>{`
        .custom-scrollbar::-webkit-scrollbar {
          width: 6px;
        }
        .custom-scrollbar::-webkit-scrollbar-track {
          background: rgba(255, 255, 255, 0.05);
        }
        .custom-scrollbar::-webkit-scrollbar-thumb {
          background: rgba(255, 255, 255, 0.2);
          border-radius: 3px;
        }
        .custom-scrollbar::-webkit-scrollbar-thumb:hover {
          background: rgba(255, 255, 255, 0.3);
        }
      `}</style>
    </div>
  );
};

export default Dashboard;