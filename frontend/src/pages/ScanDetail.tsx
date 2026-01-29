import { useState, useEffect } from "react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Activity, ArrowLeft, Calendar, Download, AlertCircle, CheckCircle } from "lucide-react";
import { Link, useParams } from "react-router-dom";
import { useAuth } from "@/contexts/AuthContext";
import { toast } from "sonner";

const ScanDetail = () => {
  const { scanId } = useParams();
  const { user } = useAuth();
  const [scan, setScan] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchScanDetail();
  }, [scanId]);

  const fetchScanDetail = async () => {
    try {
      const response = await fetch(`http://localhost:5000/api/scans/${scanId}`);
      const data = await response.json();

      if (data.success) {
        setScan(data.scan);
      } else {
        toast.error("Scan not found");
      }
    } catch (error) {
      console.error("Error fetching scan:", error);
      toast.error("Failed to load scan details");
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <Activity className="h-12 w-12 animate-spin mx-auto text-primary mb-4" />
          <p className="text-muted-foreground">Loading scan details...</p>
        </div>
      </div>
    );
  }

  if (!scan) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <p className="text-muted-foreground">Scan not found</p>
          <Link to="/patient/dashboard">
            <Button className="mt-4">Back to Dashboard</Button>
          </Link>
        </div>
      </div>
    );
  }

  const isAbnormal = scan.prediction === "Abnormal";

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
                MRI Scan Details
              </span>
            </div>
          </div>
        </div>
      </nav>

      <div className="container mx-auto px-4 py-8 max-w-6xl">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-4xl font-bold mb-2 capitalize">{scan.region} Spine MRI Analysis</h1>
          <div className="flex items-center gap-4 text-muted-foreground">
            <span className="flex items-center gap-2">
              <Calendar className="h-4 w-4" />
              {new Date(scan.created_at).toLocaleDateString('en-US', { 
                month: 'long', 
                day: 'numeric', 
                year: 'numeric',
                hour: '2-digit',
                minute: '2-digit'
              })}
            </span>
            <span>•</span>
            <span>Scan ID: #{scan.id}</span>
          </div>
        </div>

        {/* Images */}
        <div className="grid md:grid-cols-2 gap-6 mb-8">
          <Card className="p-6">
            <h2 className="text-xl font-semibold mb-4">Original MRI Scan</h2>
            <div className="rounded-lg overflow-hidden border-2 border-border">
              <img 
                src={scan.image_url.startsWith('http') ? scan.image_url : `http://localhost:5000/uploads/${scan.image_filename}`}
                alt="MRI Scan" 
                className="w-full h-auto"
              />
            </div>
          </Card>

          {scan.heatmap_url && (
            <Card className="p-6">
              <h2 className="text-xl font-semibold mb-4">AI Detection (GRAD-CAM)</h2>
              <div className="rounded-lg overflow-hidden border-2 border-primary">
                <img 
                  src={scan.heatmap_url.startsWith('http') ? scan.heatmap_url : `http://localhost:5000${scan.heatmap_url}`}
                  alt="GRAD-CAM Heatmap" 
                  className="w-full h-auto"
                />
              </div>
              <p className="text-sm text-muted-foreground mt-3">
                <strong>Heat Map Visualization:</strong> Red/warm areas indicate regions where the AI model detected potential abnormalities or areas of concern.
              </p>
            </Card>
          )}
        </div>

        {/* Diagnosis */}
        <Card className="p-8 mb-6">
          <div className="flex items-start gap-4 mb-6">
            {isAbnormal ? (
              <AlertCircle className="h-12 w-12 text-warning flex-shrink-0" />
            ) : (
              <CheckCircle className="h-12 w-12 text-success flex-shrink-0" />
            )}
            <div className="flex-1">
              <h2 className="text-3xl font-bold mb-2">
                AI Diagnosis: <span className={isAbnormal ? "text-warning" : "text-success"}>
                  {scan.prediction}
                </span>
              </h2>
              <p className="text-muted-foreground">
                Confidence Level: {(scan.confidence * 100).toFixed(1)}%
              </p>
            </div>
          </div>

          <div className="grid md:grid-cols-2 gap-6">
            <div>
              <h3 className="font-semibold mb-2">Scan Details</h3>
              <ul className="space-y-2 text-sm">
                <li><strong>Region:</strong> {scan.region === 'cervical' ? 'Cervical (Neck)' : 'Lumbar (Lower Back)'} Spine</li>
                <li><strong>Patient:</strong> {scan.patient_name}</li>
                <li><strong>Analysis Date:</strong> {new Date(scan.created_at).toLocaleDateString()}</li>
                <li><strong>Status:</strong> <span className={isAbnormal ? "text-warning" : "text-success"}>{scan.prediction}</span></li>
              </ul>
            </div>

            <div>
              <h3 className="font-semibold mb-2">AI Model Information</h3>
              <ul className="space-y-2 text-sm">
                <li><strong>Model Used:</strong> {scan.region === 'cervical' ? 'Cervical' : 'Lumbar'} Spine CNN</li>
                <li><strong>Detection Method:</strong> Deep Learning with GRAD-CAM</li>
                <li><strong>Accuracy:</strong> {(scan.confidence * 100).toFixed(1)}%</li>
                <li><strong>Processing:</strong> Automated AI Analysis</li>
              </ul>
            </div>
          </div>
        </Card>

        {/* Detailed Analysis */}
        <Card className={`p-6 mb-6 ${isAbnormal ? 'bg-warning/5 border-warning/20' : 'bg-success/5 border-success/20'}`}>
          <h2 className="text-2xl font-semibold mb-4">Detailed Analysis</h2>
          <div className="prose max-w-none">
            {isAbnormal ? (
              <>
                <p className="mb-4">
                  <strong>Findings:</strong> The AI analysis has detected abnormalities in your {scan.region} spine MRI scan. 
                  The highlighted areas in the GRAD-CAM visualization show regions that deviate from normal spinal structure patterns.
                </p>
                <p className="mb-4">
                  <strong>What this means:</strong> Abnormalities could indicate conditions such as:
                </p>
                <ul className="list-disc list-inside space-y-1 mb-4">
                  <li>Disc herniation or bulging</li>
                  <li>Spinal stenosis</li>
                  <li>Degenerative disc disease</li>
                  <li>Compression fractures</li>
                  <li>Other structural changes</li>
                </ul>
                <p className="mb-4">
                  <strong>⚠️ Important:</strong> This AI analysis is a screening tool and should not replace professional medical diagnosis. 
                  We strongly recommend scheduling an appointment with a spine specialist for detailed evaluation and treatment planning.
                </p>
              </>
            ) : (
              <>
                <p className="mb-4">
                  <strong>Findings:</strong> The AI analysis shows no significant abnormalities in your {scan.region} spine MRI scan. 
                  The spinal structure appears within normal parameters.
                </p>
                <p className="mb-4">
                  <strong>What this means:</strong> Your spine shows:
                </p>
                <ul className="list-disc list-inside space-y-1 mb-4">
                  <li>Normal disc spacing and alignment</li>
                  <li>No visible compressions or herniations</li>
                  <li>Healthy vertebral structure</li>
                  <li>No signs of significant degeneration</li>
                </ul>
                <p className="mb-4">
                  <strong>✓ Recommendations:</strong> Continue maintaining good spine health through:
                </p>
                <ul className="list-disc list-inside space-y-1 mb-4">
                  <li>Regular exercise and core strengthening</li>
                  <li>Maintaining proper posture</li>
                  <li>Avoiding prolonged sitting or heavy lifting</li>
                  <li>Annual check-ups as needed</li>
                </ul>
              </>
            )}
          </div>
        </Card>

        {/* Actions */}
        <div className="flex gap-4">
          <Link to="/patient/appointments" className="flex-1">
            <Button variant="hero" size="lg" className="w-full">
              <Calendar className="h-4 w-4 mr-2" />
              Book Specialist Appointment
            </Button>
          </Link>
          <Button variant="outline" size="lg">
            <Download className="h-4 w-4 mr-2" />
            Download Report
          </Button>
          <Link to="/patient/ai-chat">
            <Button variant="outline" size="lg">
              Ask AI Assistant
            </Button>
          </Link>
        </div>
      </div>
    </div>
  );
};

export default ScanDetail;
