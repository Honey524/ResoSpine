import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Activity, FileText, ArrowLeft, Download, Eye } from "lucide-react";
import { Link } from "react-router-dom";
import { useAuth } from "@/contexts/AuthContext";

const MedicalHistory = () => {
  const { user } = useAuth();
  const [reports] = useState([
    {
      id: 1,
      title: "Lumbar Spine MRI",
      date: "2026-01-15",
      doctor: "Dr. Sarah Johnson",
      result: "Normal",
      confidence: "95%",
      summary: "No significant abnormalities detected. Normal disc spacing and alignment.",
    },
    {
      id: 2,
      title: "Cervical Spine MRI",
      date: "2025-12-28",
      doctor: "Dr. Michael Chen",
      result: "Mild Abnormality",
      confidence: "87%",
      summary: "Mild disc bulge at C5-C6. Recommend physiotherapy and follow-up in 3 months.",
    },
    {
      id: 3,
      title: "Full Spine X-Ray",
      date: "2025-11-10",
      doctor: "Dr. Emily Davis",
      result: "Normal",
      confidence: "92%",
      summary: "Normal spinal curvature. No fractures or abnormalities detected.",
    },
  ]);

  return (
    <div className="min-h-screen bg-gradient-to-br from-background via-muted to-secondary/20">
      {/* Navigation */}
      <nav className="border-b border-border/40 bg-card/80 backdrop-blur-sm sticky top-0 z-50">
        <div className="container mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Link to="/patient/dashboard">
              <Button variant="ghost" size="sm">
                <ArrowLeft className="h-4 w-4 mr-2" />
                Back
              </Button>
            </Link>
            <div className="flex items-center gap-2">
              <Activity className="h-8 w-8 text-primary" />
              <span className="text-2xl font-bold bg-gradient-to-r from-primary to-accent bg-clip-text text-transparent">
                Medical History
              </span>
            </div>
          </div>
        </div>
      </nav>

      <div className="container mx-auto px-4 py-8 max-w-5xl">
        <h1 className="text-3xl font-bold mb-6">Your Medical Reports</h1>

        <div className="space-y-4">
          {reports.map((report) => (
            <Card key={report.id} className="p-6">
              <div className="flex items-start justify-between">
                <div className="flex gap-4">
                  <div className="h-12 w-12 rounded-lg bg-primary/10 flex items-center justify-center flex-shrink-0">
                    <FileText className="h-6 w-6 text-primary" />
                  </div>
                  <div className="flex-1">
                    <h3 className="font-semibold text-lg mb-1">{report.title}</h3>
                    <p className="text-sm text-muted-foreground mb-2">
                      {new Date(report.date).toLocaleDateString()} • {report.doctor}
                    </p>
                    <div className="flex gap-4 mb-3">
                      <div>
                        <span className="text-xs text-muted-foreground">Result:</span>
                        <span
                          className={`ml-2 text-sm font-medium ${
                            report.result === "Normal" ? "text-success" : "text-warning"
                          }`}
                        >
                          {report.result}
                        </span>
                      </div>
                      <div>
                        <span className="text-xs text-muted-foreground">Confidence:</span>
                        <span className="ml-2 text-sm font-medium">{report.confidence}</span>
                      </div>
                    </div>
                    <p className="text-sm bg-muted/50 p-3 rounded-md">{report.summary}</p>
                  </div>
                </div>
                <div className="flex gap-2 ml-4">
                  <Button variant="outline" size="sm">
                    <Eye className="h-4 w-4 mr-2" />
                    View
                  </Button>
                  <Button variant="outline" size="sm">
                    <Download className="h-4 w-4 mr-2" />
                    Download
                  </Button>
                </div>
              </div>
            </Card>
          ))}
        </div>
      </div>
    </div>
  );
};

export default MedicalHistory;
