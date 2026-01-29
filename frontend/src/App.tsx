import { Toaster } from "@/components/ui/toaster";
import { Toaster as Sonner } from "@/components/ui/sonner";
import { TooltipProvider } from "@/components/ui/tooltip";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import { AuthProvider } from "./contexts/AuthContext";
import { ProtectedRoute } from "./components/ProtectedRoute";
import Index from "./pages/Index";
import Auth from "./pages/Auth";
import PatientDashboard from "./pages/PatientDashboard";
import DoctorDashboard from "./pages/DoctorDashboard";
import DoctorAIChat from "./pages/DoctorAIChat";
import ManageSchedule from "./pages/ManageSchedule";
import PatientRecords from "./pages/PatientRecords";
import MRIUpload from "./pages/MRIUpload";
import AIChat from "./pages/AIChat";
import Appointments from "./pages/Appointments";
import MedicalHistory from "./pages/MedicalHistory";
import ScanDetail from "./pages/ScanDetail";
import NotFound from "./pages/NotFound";

const queryClient = new QueryClient();

const App = () => (
  <QueryClientProvider client={queryClient}>
    <TooltipProvider>
      <Toaster />
      <Sonner />
      <BrowserRouter>
        <AuthProvider>
          <Routes>
            <Route path="/" element={<Index />} />
            <Route path="/auth" element={<Auth />} />
            <Route 
              path="/patient/dashboard" 
              element={
                <ProtectedRoute allowedRoles={['patient']}>
                  <PatientDashboard />
                </ProtectedRoute>
              } 
            />
            <Route 
              path="/patient/upload" 
              element={
                <ProtectedRoute allowedRoles={['patient']}>
                  <MRIUpload />
                </ProtectedRoute>
              } 
            />
            <Route 
              path="/patient/ai-chat" 
              element={
                <ProtectedRoute allowedRoles={['patient']}>
                  <AIChat />
                </ProtectedRoute>
              } 
            />
            <Route 
              path="/patient/appointments" 
              element={
                <ProtectedRoute allowedRoles={['patient']}>
                  <Appointments />
                </ProtectedRoute>
              } 
            />
            <Route 
              path="/patient/history" 
              element={
                <ProtectedRoute allowedRoles={['patient']}>
                  <MedicalHistory />
                </ProtectedRoute>
              } 
            />
            <Route 
              path="/patient/scan/:scanId" 
              element={
                <ProtectedRoute allowedRoles={['patient']}>
                  <ScanDetail />
                </ProtectedRoute>
              } 
            />
            <Route 
              path="/doctor/dashboard" 
              element={
                <ProtectedRoute allowedRoles={['doctor']}>
                  <DoctorDashboard />
                </ProtectedRoute>
              } 
            />
            <Route 
              path="/doctor/ai-chat" 
              element={
                <ProtectedRoute allowedRoles={['doctor']}>
                  <DoctorAIChat />
                </ProtectedRoute>
              } 
            />
            <Route 
              path="/doctor/schedule"
              element={
                <ProtectedRoute allowedRoles={['doctor']}>
                  <ManageSchedule />
                </ProtectedRoute>
              }
            />
            <Route
              path="/doctor/patients"
              element={
                <ProtectedRoute allowedRoles={['doctor']}>
                  <PatientRecords />
                </ProtectedRoute>
              }
            />
            <Route
              path="/doctor/patient/:patientId"
              element={
                <ProtectedRoute allowedRoles={['doctor']}>
                  <PatientRecords />
                </ProtectedRoute>
              }
            />
            {/* ADD ALL CUSTOM ROUTES ABOVE THE CATCH-ALL "*" ROUTE */}
            <Route path="*" element={<NotFound />} />
          </Routes>
        </AuthProvider>
      </BrowserRouter>
    </TooltipProvider>
  </QueryClientProvider>
);

export default App;
