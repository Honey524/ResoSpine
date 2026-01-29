import { useState, useEffect } from "react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Activity, Calendar, FileText, Upload, MessageSquare, User, LogOut } from "lucide-react";
import { Link } from "react-router-dom";
import { useAuth } from "@/contexts/AuthContext";
import { toast } from "sonner";

const PatientDashboard = () => {
  const { user, logout } = useAuth();
  const [scans, setScans] = useState<any[]>([]);
  const [appointments, setAppointments] = useState<any[]>([]);
  const [doctors, setDoctors] = useState<any[]>([]);
  const [showBooking, setShowBooking] = useState(false);
  const [loadingBooking, setLoadingBooking] = useState(false);
  const [bookingData, setBookingData] = useState({
    doctor_id: "",
    date: "",
    time: "",
    notes: "",
    type: "consultation",
  });

  useEffect(() => {
    fetchPatientData();
  }, []);

  const fetchPatientData = async () => {
    try {
      if (!user?.id) return;
      
      // Fetch appointments from backend
      const appointmentsRes = await fetch(`http://localhost:5000/api/appointments?user_id=${user.id}&role=patient`);
      const appointmentsData = await appointmentsRes.json();
      
      if (appointmentsData.success) {
        setAppointments(appointmentsData.appointments);
      }
      
      // Fetch scans from backend
      const scansRes = await fetch(`http://localhost:5000/api/scans?patient_id=${user.id}`);
      const scansData = await scansRes.json();
      
      if (scansData.success) {
        setScans(scansData.scans);
      }
      // fetch doctors for booking
      const doctorsRes = await fetch("http://localhost:5000/api/doctors");
      const doctorsData = await doctorsRes.json();
      if (doctorsData.success) setDoctors(doctorsData.doctors || []);
    } catch (error) {
      toast.error("Failed to load patient data");
      console.error("Error:", error);
    }
  };

  const handleBookAppointment = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();

    if (!user?.id || !bookingData.doctor_id || !bookingData.date || !bookingData.time) {
      toast.error('Please fill all required fields');
      return;
    }

    setLoadingBooking(true);

    try {
      const resp = await fetch('http://localhost:5000/api/appointments', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          patient_id: user.id,
          doctor_id: parseInt(bookingData.doctor_id),
          date: bookingData.date,
          time: bookingData.time,
          type: bookingData.type === 'mri_consultation' ? 'MRI+Consultation' : 'Consultation',
          notes: bookingData.notes,
          payment: { amount: 0 }
        }),
      });

      const data = await resp.json();
      if (data.success) {
        toast.success('Appointment booked successfully');
        setAppointments([data.appointment, ...appointments]);
        setShowBooking(false);
        setBookingData({ doctor_id: '', date: '', time: '', notes: '', type: 'consultation' });
      } else {
        toast.error(data.error || 'Failed to create appointment');
      }
    } catch (error) {
      console.error('Error booking appointment:', error);
      toast.error('Failed to book appointment');
    } finally {
      setLoadingBooking(false);
    }
  };

  const handleLogout = () => {
    logout();
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-background via-muted to-secondary/20">
      {/* Navigation */}
      <nav className="border-b border-border/40 bg-card/80 backdrop-blur-sm sticky top-0 z-50">
        <div className="container mx-auto px-4 py-4 flex items-center justify-between">
          <Link to="/" className="flex items-center gap-2">
            <Activity className="h-8 w-8 text-primary" />
            <span className="text-2xl font-bold bg-gradient-to-r from-primary to-accent bg-clip-text text-transparent">
              ResoSpine
            </span>
          </Link>
          <div className="flex items-center gap-4">
            <div className="text-right hidden sm:block">
              <div className="text-sm font-medium">{user?.name || 'Patient'}</div>
              <div className="text-xs text-muted-foreground">{user?.email}</div>
            </div>
            <Button variant="ghost" size="sm">
              <User className="h-4 w-4 mr-2" />
              Profile
            </Button>
            <Button variant="ghost" size="sm" onClick={handleLogout}>
              <LogOut className="h-4 w-4 mr-2" />
              Logout
            </Button>
          </div>
        </div>
      </nav>
      <div className="container mx-auto px-4 py-8">
        {/* Welcome Section */}
        <div className="mb-8">
          <h1 className="text-4xl font-bold mb-2">Welcome, {user?.name || 'Patient'}!</h1>
          <p className="text-muted-foreground text-lg">Manage your spine health journey</p>
        </div>

        {/* Quick Actions */}
        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <Link to="/patient/upload" className="h-full">
            <Card className="p-6 h-full flex flex-col justify-between hover:shadow-lg transition-all cursor-pointer border-border/50 bg-gradient-to-br from-primary/10 to-primary/5 hover:scale-105">
              <div>
                <Upload className="h-12 w-12 text-primary mb-4" />
                <h3 className="font-semibold text-lg mb-1">Upload MRI</h3>
                <p className="text-sm text-muted-foreground">Get instant AI analysis</p>
              </div>
            </Card>
          </Link>

          <div className="h-full">
            <Card className="p-6 h-full flex flex-col justify-between hover:shadow-lg transition-all cursor-pointer border-border/50 bg-gradient-to-br from-accent/10 to-accent/5 hover:scale-105">
              <div>
                <Calendar className="h-12 w-12 text-accent mb-4" />
                <h3 className="font-semibold text-lg mb-1">Book Appointment</h3>
                <p className="text-sm text-muted-foreground">Schedule with specialists</p>
              </div>
              <div className="mt-4">
                <Button onClick={() => setShowBooking(true)}>Book Now</Button>
              </div>
            </Card>
          </div>

          <Link to="/patient/ai-chat" className="h-full">
            <Card className="p-6 h-full flex flex-col justify-between hover:shadow-lg transition-all cursor-pointer border-border/50 bg-gradient-to-br from-success/10 to-success/5 hover:scale-105">
              <div>
                <MessageSquare className="h-12 w-12 text-success mb-4" />
                <h3 className="font-semibold text-lg mb-1">AI Treatment Chat</h3>
                <p className="text-sm text-muted-foreground">Get instant guidance</p>
              </div>
            </Card>
          </Link>

          <Link to="/patient/history" className="h-full">
            <Card className="p-6 h-full flex flex-col justify-between hover:shadow-lg transition-all cursor-pointer border-border/50 bg-gradient-to-br from-warning/10 to-warning/5 hover:scale-105">
              <div>
                <FileText className="h-12 w-12 text-warning mb-4" />
                <h3 className="font-semibold text-lg mb-1">Medical History</h3>
                <p className="text-sm text-muted-foreground">View past reports</p>
              </div>
            </Card>
          </Link>
        </div>

        {/* Recent Scans */}
        <div className="grid lg:grid-cols-3 gap-8">
          <div className="lg:col-span-2">
            <Card className="p-6 border-border/50">
              <h2 className="text-2xl font-semibold mb-6">Recent MRI Scans</h2>
              <div className="space-y-4">
                {scans.length === 0 ? (
                  <p className="text-center text-muted-foreground py-8">No MRI scans yet. Upload your first scan!</p>
                ) : (
                  scans.slice(0, 3).map((scan: any) => (
                    <Link to={`/patient/scan/${scan.id}`} key={scan.id}>
                      <div className="flex items-center justify-between p-4 rounded-lg bg-muted/50 hover:bg-muted transition-colors cursor-pointer">
                        <div className="flex items-center gap-4">
                          <div className={`h-12 w-12 rounded-lg flex items-center justify-center ${
                            scan.prediction === 'Normal' ? 'bg-success/10' : 'bg-warning/10'
                          }`}>
                            <FileText className={`h-6 w-6 ${
                              scan.prediction === 'Normal' ? 'text-success' : 'text-warning'
                            }`} />
                          </div>
                          <div>
                            <div className="font-semibold capitalize">{scan.region} Spine MRI</div>
                            <div className="text-sm text-muted-foreground">
                              {new Date(scan.created_at).toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric' })}
                            </div>
                          </div>
                        </div>
                        <div className="text-right">
                          <span className={`inline-flex px-3 py-1 rounded-full text-xs font-medium ${
                            scan.prediction === 'Normal' ? 'bg-success/10 text-success' : 'bg-warning/10 text-warning'
                          }`}>
                            {scan.prediction}
                          </span>
                          {scan.confidence && (
                            <div className="text-xs text-muted-foreground mt-1">
                              {(scan.confidence * 100).toFixed(0)}% confident
                            </div>
                          )}
                        </div>
                      </div>
                    </Link>
                  ))
                )}

                <Link to="/patient/upload">
                  <Button variant="outline" className="w-full mt-4">
                    <Upload className="h-4 w-4 mr-2" />
                    Upload New Scan
                  </Button>
                </Link>
              </div>
            </Card>
          </div>

          {/* Upcoming Appointments */}
          <div>
            <Card className="p-6 border-border/50">
              <h2 className="text-xl font-semibold mb-6">Upcoming Appointments</h2>
              <div className="space-y-4">
                {appointments.length === 0 ? (
                  <p className="text-center text-muted-foreground py-4">No upcoming appointments</p>
                ) : (
                  appointments.slice(0, 3).map((appointment: any) => (
                    <div key={appointment.id} className="p-4 rounded-lg bg-primary/5 border border-primary/20">
                      <div className="flex items-center justify-between mb-2">
                        <span className="text-sm font-medium text-primary">
                          {new Date(appointment.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}
                        </span>
                        <span className="text-sm text-muted-foreground">{appointment.time}</span>
                      </div>
                      <div className="font-semibold mb-1">{appointment.doctor_name}</div>
                      <div className="text-sm text-muted-foreground">{appointment.doctor_specialization || 'Specialist'}</div>
                      <span className={`inline-block mt-2 px-2 py-1 rounded text-xs ${
                        appointment.status === 'confirmed' ? 'bg-success/10 text-success' : 'bg-warning/10 text-warning'
                      }`}>
                        {appointment.status}
                      </span>
                    </div>
                  ))
                )}

                <Link to="/patient/appointments">
                  <Button variant="outline" className="w-full">
                    <Calendar className="h-4 w-4 mr-2" />
                    Book New Appointment
                  </Button>
                </Link>
              </div>
            </Card>
          </div>
        </div>
        {showBooking && (
          <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50">
            <div className="bg-white rounded-lg p-6 w-full max-w-md">
              <h2 className="text-xl font-semibold mb-4">Book New Appointment</h2>
              <form onSubmit={handleBookAppointment} className="space-y-3">
                <div>
                  <label className="block text-sm">Select Doctor</label>
                  <select
                    className="w-full mt-1 p-2 border rounded-md"
                    value={bookingData.doctor_id}
                    onChange={(e) => setBookingData({ ...bookingData, doctor_id: e.target.value })}
                    required
                  >
                    <option value="">Choose a doctor...</option>
                    {doctors.map((d) => (
                      <option key={d.id} value={d.id}>{d.name} - {d.specialization}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-sm">Type</label>
                  <select
                    className="w-full mt-1 p-2 border rounded-md"
                    value={bookingData.type}
                    onChange={(e) => setBookingData({ ...bookingData, type: e.target.value })}
                  >
                    <option value="consultation">Consultation</option>
                    <option value="mri_consultation">MRI + Consultation</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm">Preferred Date</label>
                  <input
                    type="date"
                    className="w-full mt-1 p-2 border rounded-md"
                    value={bookingData.date}
                    onChange={(e) => setBookingData({ ...bookingData, date: e.target.value })}
                    required
                    min={new Date().toISOString().split('T')[0]}
                  />
                </div>
                <div>
                  <label className="block text-sm">Preferred Time</label>
                  <input
                    type="time"
                    className="w-full mt-1 p-2 border rounded-md"
                    value={bookingData.time}
                    onChange={(e) => setBookingData({ ...bookingData, time: e.target.value })}
                    required
                  />
                </div>
                <div>
                  <label className="block text-sm">Notes</label>
                  <textarea
                    className="w-full mt-1 p-2 border rounded-md"
                    rows={3}
                    value={bookingData.notes}
                    onChange={(e) => setBookingData({ ...bookingData, notes: e.target.value })}
                    placeholder="Brief description..."
                  />
                </div>
                <div className="flex gap-2 justify-end">
                  <Button type="button" variant="outline" onClick={() => setShowBooking(false)}>Cancel</Button>
                  <Button type="submit" disabled={loadingBooking}>{loadingBooking ? 'Processing...' : 'Pay & Book'}</Button>
                </div>
              </form>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default PatientDashboard;
