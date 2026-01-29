import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Activity, Calendar, Users, FileText, LogOut, User, MessageSquare, TrendingUp } from "lucide-react";
import { Link } from "react-router-dom";
import { useAuth } from "@/contexts/AuthContext";
import { useState, useEffect, useCallback } from "react";
import { toast } from "sonner";
import ProfileCard from "@/components/ProfileCard";

interface Appointment {
  id: number;
  patient_name: string;
  date: string;
  time: string;
  type: string;
  status: string;
  patient_id: number;
}

interface Scan {
  id: number;
  patient_id: number;
  patient_name?: string;
  image_url: string;
  region: string;
  prediction: string;
  confidence: number;
  created_at: string;
}

const DoctorDashboard = () => {
  const { user, logout } = useAuth();
  const [appointments, setAppointments] = useState<Appointment[]>([]);
  const [recentScans, setRecentScans] = useState<Scan[]>([]);
  const [stats, setStats] = useState({
    todayAppointments: 0,
    totalPatients: 0,
    pendingReviews: 0,
    monthlyCount: 0
  });
  const [loading, setLoading] = useState(true);

  const fetchDashboardData = useCallback(async () => {
    if (!user?.id) return;

    try {
      setLoading(true);

      // Fetch doctor's appointments
      const appointmentsRes = await fetch(`http://localhost:5000/api/appointments?user_id=${user.id}&role=doctor`);
      const appointmentsData = await appointmentsRes.json();

      if (appointmentsData.success) {
        const allAppointments = appointmentsData.appointments || [];
        setAppointments(allAppointments);

        // Calculate today's appointments
        const today = new Date().toISOString().split('T')[0];
        const todayAppts = allAppointments.filter((apt: Appointment) =>
          apt.date?.startsWith(today)
        );

        // Calculate pending appointments
        const pending = allAppointments.filter((apt: Appointment) =>
          apt.status === 'pending' || apt.status === 'scheduled'
        );

        // Calculate unique patients
        const uniquePatients = new Set(allAppointments.map((apt: Appointment) => apt.patient_id));

        // Calculate this month's appointments
        const currentMonth = new Date().getMonth();
        const currentYear = new Date().getFullYear();
        const monthlyAppts = allAppointments.filter((apt: Appointment) => {
          const aptDate = new Date(apt.date);
          return aptDate.getMonth() === currentMonth && aptDate.getFullYear() === currentYear;
        });

        setStats({
          todayAppointments: todayAppts.length,
          totalPatients: uniquePatients.size,
          pendingReviews: pending.length,
          monthlyCount: monthlyAppts.length
        });
      }

      // Fetch all scans to show recent ones
      const scansRes = await fetch('http://localhost:5000/api/scans');
      const scansData = await scansRes.json();

      if (scansData.success) {
        // Sort by most recent and take top 5
        const sortedScans = (scansData.scans || [])
          .sort((a: Scan, b: Scan) =>
            new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
          )
          .slice(0, 5);
        setRecentScans(sortedScans);
      }

    } catch (error) {
      console.error("Error fetching dashboard data:", error);
      toast.error("Failed to load dashboard data");
    } finally {
      setLoading(false);
    }
  }, [user?.id]);

  useEffect(() => {
    fetchDashboardData();
  }, [fetchDashboardData]);

  const handleLogout = () => {
    logout();
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
  };

  const formatTime = (timeString: string) => {
    if (!timeString) return '';
    return timeString;
  };

  

  return (
    <div className="min-h-screen bg-gradient-to-br from-background via-muted to-secondary/20">
      {/* Navigation */}
      <nav className="border-b border-border/40 bg-card/80 backdrop-blur-sm sticky top-0 z-50">
        <div className="container mx-auto px-3 sm:px-4 lg:px-6 py-3 sm:py-4 flex items-center justify-between">
          <Link to="/" className="flex items-center gap-1.5 sm:gap-2">
            <Activity className="h-6 w-6 sm:h-8 sm:w-8 text-primary" />
            <span className="text-lg sm:text-2xl font-bold bg-gradient-to-r from-primary to-accent bg-clip-text text-transparent">
              ResoSpine
            </span>
          </Link>
          <div className="flex items-center gap-1 sm:gap-2 md:gap-4">
            <div className="hidden sm:flex">
              <ProfileCard compact />
            </div>
            <Button variant="ghost" size="sm" onClick={handleLogout}>
              <LogOut className="h-4 w-4 sm:mr-2" />
              <span className="hidden sm:inline">Logout</span>
            </Button>
          </div>
        </div>
      </nav>

      <div className="container mx-auto px-3 sm:px-4 lg:px-6 py-4 sm:py-6 lg:py-8">
        {/* Welcome Section */}
        <div className="mb-4 sm:mb-6 lg:mb-8">
          <h1 className="text-2xl sm:text-3xl lg:text-4xl font-bold mb-1 sm:mb-2">Welcome, Dr. {user?.name?.split(' ')[user?.name?.split(' ').length - 1] || 'Doctor'}!</h1>
          <p className="text-muted-foreground text-sm sm:text-base lg:text-lg">
            {user?.specialization ? `${user.specialization} - ` : ''}Your patient dashboard for today
          </p>
        </div>

        {/* Statistics Cards */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4 lg:gap-6 mb-4 sm:mb-6 lg:mb-8">
          <Card className="p-3 sm:p-4 lg:p-6 border-border/50 bg-gradient-to-br from-primary/10 to-primary/5">
            <div className="flex items-center justify-between mb-2 sm:mb-3 lg:mb-4">
              <Calendar className="h-6 w-6 sm:h-7 sm:w-7 lg:h-8 lg:w-8 text-primary" />
              <TrendingUp className="h-4 w-4 sm:h-5 sm:w-5 text-success hidden sm:block" />
            </div>
            <div className="text-xl sm:text-2xl lg:text-3xl font-bold mb-0.5 sm:mb-1">{stats.todayAppointments}</div>
            <div className="text-xs sm:text-sm text-muted-foreground">Today's Appointments</div>
          </Card>

          <Card className="p-3 sm:p-4 lg:p-6 border-border/50 bg-gradient-to-br from-accent/10 to-accent/5">
            <div className="flex items-center justify-between mb-2 sm:mb-3 lg:mb-4">
              <Users className="h-6 w-6 sm:h-7 sm:w-7 lg:h-8 lg:w-8 text-accent" />
              <TrendingUp className="h-4 w-4 sm:h-5 sm:w-5 text-success hidden sm:block" />
            </div>
            <div className="text-xl sm:text-2xl lg:text-3xl font-bold mb-0.5 sm:mb-1">{stats.totalPatients}</div>
            <div className="text-xs sm:text-sm text-muted-foreground">Total Patients</div>
          </Card>

          <Card className="p-3 sm:p-4 lg:p-6 border-border/50 bg-gradient-to-br from-success/10 to-success/5">
            <div className="flex items-center justify-between mb-2 sm:mb-3 lg:mb-4">
              <FileText className="h-6 w-6 sm:h-7 sm:w-7 lg:h-8 lg:w-8 text-success" />
              <TrendingUp className="h-4 w-4 sm:h-5 sm:w-5 text-success hidden sm:block" />
            </div>
            <div className="text-xl sm:text-2xl lg:text-3xl font-bold mb-0.5 sm:mb-1">{stats.pendingReviews}</div>
            <div className="text-xs sm:text-sm text-muted-foreground">Pending Reviews</div>
          </Card>

          <Card className="p-3 sm:p-4 lg:p-6 border-border/50 bg-gradient-to-br from-warning/10 to-warning/5">
            <div className="flex items-center justify-between mb-2 sm:mb-3 lg:mb-4">
              <Activity className="h-6 w-6 sm:h-7 sm:w-7 lg:h-8 lg:w-8 text-warning" />
              <TrendingUp className="h-4 w-4 sm:h-5 sm:w-5 text-success hidden sm:block" />
            </div>
            <div className="text-xl sm:text-2xl lg:text-3xl font-bold mb-0.5 sm:mb-1">{stats.monthlyCount}</div>
            <div className="text-xs sm:text-sm text-muted-foreground">This Month</div>
          </Card>
        </div>

        {/* Main Content */}
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-3 sm:gap-4 lg:gap-8 mb-4 sm:mb-6 lg:mb-8">
          {/* Quick Actions */}
          <Link to="/doctor/ai-chat" className="h-full">
            <Card className="p-4 sm:p-5 lg:p-6 h-full flex flex-col justify-between hover:shadow-lg transition-all cursor-pointer border-border/50 bg-gradient-to-br from-primary/10 to-primary/5 hover:scale-105">
              <div>
                <MessageSquare className="h-8 w-8 sm:h-10 sm:w-10 lg:h-12 lg:w-12 text-primary mb-2 sm:mb-3 lg:mb-4" />
                <h3 className="font-semibold text-base sm:text-lg mb-1">AI Clinical Assistant</h3>
                <p className="text-xs sm:text-sm text-muted-foreground">Get AI-powered clinical insights and treatment recommendations</p>
              </div>
            </Card>
          </Link>

          <div>
            <Link to="/doctor/schedule">
              <Card className="p-4 sm:p-5 lg:p-6 h-full flex flex-col justify-between hover:shadow-lg transition-all cursor-pointer border-border/50 bg-gradient-to-br from-accent/10 to-accent/5 hover:scale-105">
                <div>
                  <Calendar className="h-8 w-8 sm:h-10 sm:w-10 lg:h-12 lg:w-12 text-accent mb-2 sm:mb-3 lg:mb-4" />
                  <h3 className="font-semibold text-base sm:text-lg mb-1">Manage Schedule</h3>
                  <p className="text-xs sm:text-sm text-muted-foreground">View and manage your appointments</p>
                </div>
              </Card>
            </Link>
          </div>

          <div className="sm:col-span-2 lg:col-span-1">
            <Link to="/doctor/patients">
              <Card className="p-4 sm:p-5 lg:p-6 h-full flex flex-col justify-between hover:shadow-lg transition-all cursor-pointer border-border/50 bg-gradient-to-br from-success/10 to-success/5 hover:scale-105">
                <div>
                  <FileText className="h-8 w-8 sm:h-10 sm:w-10 lg:h-12 lg:w-12 text-success mb-2 sm:mb-3 lg:mb-4" />
                  <h3 className="font-semibold text-base sm:text-lg mb-1">Patient Records</h3>
                  <p className="text-xs sm:text-sm text-muted-foreground">Access complete medical histories</p>
                </div>
              </Card>
            </Link>
          </div>
        </div>

        {/* Appointments and Recent Reports */}
        <div className="grid lg:grid-cols-3 gap-4 sm:gap-6 lg:gap-8">
          {/* Today's Appointments */}
          <div className="lg:col-span-2">
            <Card className="p-4 sm:p-5 lg:p-6 border-border/50">
              <div className="flex items-center justify-between mb-4 sm:mb-6">
                <h2 className="text-lg sm:text-xl lg:text-2xl font-semibold">Today's Appointments</h2>
                <Button variant="outline" size="sm" onClick={fetchDashboardData} className="text-xs sm:text-sm">
                  Refresh
                </Button>
              </div>
              <div className="space-y-3 sm:space-y-4">
                {loading ? (
                  <div className="text-center py-8 text-muted-foreground text-sm">
                    Loading appointments...
                  </div>
                ) : appointments.length > 0 ? (
                  appointments
                    .filter(apt => apt.date?.startsWith(new Date().toISOString().split('T')[0]))
                    .map((appointment) => (
                    <div key={appointment.id} className="flex flex-col sm:flex-row items-start sm:items-center justify-between p-3 sm:p-4 rounded-lg bg-muted/50 hover:bg-muted transition-colors gap-3 sm:gap-4">
                      <div className="flex items-center gap-3 sm:gap-4 w-full sm:w-auto">
                        <div className="h-10 w-10 sm:h-12 sm:w-12 rounded-full bg-primary/10 flex items-center justify-center flex-shrink-0">
                          <User className="h-5 w-5 sm:h-6 sm:w-6 text-primary" />
                        </div>
                        <div className="flex-1 min-w-0">
                          <div className="font-semibold text-sm sm:text-base truncate">{appointment.patient_name}</div>
                          <div className="text-xs sm:text-sm text-muted-foreground truncate">{appointment.type}</div>
                          <div className="text-xs text-muted-foreground mt-1">{formatDate(appointment.date)}</div>
                        </div>
                      </div>
                      <div className="flex items-center justify-between sm:justify-end gap-3 w-full sm:w-auto sm:text-right">
                        <div>
                          <div className="font-medium text-sm sm:text-base">{formatTime(appointment.time)}</div>
                          <div className={`text-xs px-2 py-1 rounded-full mt-1 inline-block ${
                            appointment.status === 'confirmed' || appointment.status === 'scheduled' 
                              ? 'bg-success/20 text-success' 
                              : 'bg-warning/20 text-warning'
                          }`}>
                            {appointment.status}
                          </div>
                        </div>
                        <Button variant="medical" size="sm" className="text-xs whitespace-nowrap">
                          View
                        </Button>
                      </div>
                    </div>
                  ))
                ) : (
                  <div className="text-center py-8 text-muted-foreground text-sm">
                    No appointments scheduled for today
                  </div>
                )}
              </div>
            </Card>
          </div>

          {/* Recent MRI Reports */}
          <div>
            <Card className="p-4 sm:p-5 lg:p-6 border-border/50 mb-4 sm:mb-6">
              <div className="flex items-center justify-between mb-4 sm:mb-6">
                <h2 className="text-lg sm:text-xl font-semibold">Recent MRI Scans</h2>
                <Link to="/doctor/patients" className="text-xs text-primary hover:underline">Open Patient Records</Link>
              </div>
              <div className="space-y-3 sm:space-y-4">
                {loading ? (
                  <div className="text-center py-4 text-muted-foreground text-xs sm:text-sm">
                    Loading scans...
                  </div>
                ) : recentScans.length > 0 ? (
                  recentScans.map((scan) => (
                    <div 
                      key={scan.id}
                      className={`p-3 sm:p-4 rounded-lg border ${
                        scan.prediction === 'Abnormal' 
                          ? 'bg-warning/5 border-warning/20' 
                          : 'bg-muted/50 border-border/20'
                      }`}
                    >
                      {scan.prediction === 'Abnormal' && (
                        <div className="flex items-center justify-between mb-2">
                          <span className="text-xs font-medium text-warning">Requires Review</span>
                          <span className="text-xs text-muted-foreground">
                            {(scan.confidence * 100).toFixed(0)}% confidence
                          </span>
                        </div>
                      )}
                      <div className="font-semibold text-sm mb-1">Patient #{scan.patient_id}</div>
                      <div className="text-xs sm:text-sm text-muted-foreground mb-1">
                        {scan.region?.charAt(0).toUpperCase() + scan.region?.slice(1)} - {scan.prediction}
                      </div>
                      <div className="text-xs text-muted-foreground mb-2">
                        {formatDate(scan.created_at)}
                      </div>
                      <Button 
                        variant={scan.prediction === 'Abnormal' ? 'outline' : 'ghost'} 
                        size="sm" 
                        className="w-full text-xs"
                      >
                        {scan.prediction === 'Abnormal' ? 'Review Report' : 'View Report'}
                      </Button>
                    </div>
                  ))
                ) : (
                  <div className="text-center py-4 text-muted-foreground text-xs sm:text-sm">
                    No recent scans available
                  </div>
                )}
              </div>
            </Card>

            {/* Replace Quick Stats with action links and profile */}
              <div className="space-y-4">
                <Card className="p-4 sm:p-5 lg:p-6 border-border/50">
                  <h3 className="font-semibold text-sm sm:text-base mb-3 sm:mb-4">Quick Actions</h3>
                  <div className="grid grid-cols-1 gap-3">
                    <Link to="/doctor/schedule">
                      <Button variant="outline" className="w-full">Manage Schedule</Button>
                    </Link>
                    <Link to="/doctor/patients">
                      <Button variant="ghost" className="w-full">Open Patient Records</Button>
                    </Link>
                  </div>
                </Card>
              </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default DoctorDashboard;
