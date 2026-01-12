import { useState, useEffect } from "react";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import axios from "axios";
import "@/App.css";
import Dashboard from "@/pages/Dashboard";
import Chat from "@/pages/Chat";
import Memory from "@/pages/Memory";
import Logs from "@/pages/Logs";
import { Toaster } from "@/components/ui/sonner";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
export const API = `${BACKEND_URL}/api`;

function App() {
  const [userId] = useState("demo-user-001"); // In production, use proper auth

  return (
    <div className="App">
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<Dashboard userId={userId} />} />
          <Route path="/chat" element={<Chat userId={userId} />} />
          <Route path="/memory" element={<Memory userId={userId} />} />
          <Route path="/logs" element={<Logs userId={userId} />} />
        </Routes>
      </BrowserRouter>
      <Toaster />
    </div>
  );
}

export default App;