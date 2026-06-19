import React from "react";
import Dashboard from "./components/Dashboard";
import CheckDisease from "./components/UploadPredict";
import HistoryPanel from "./components/HistoryPanel";

function App() {
  return (
    <Dashboard
      children={{
        check: <CheckDisease />,
        history: <HistoryPanel />,
      }}
    />
  );
}

export default App;