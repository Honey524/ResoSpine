import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Activity, Upload, ArrowLeft, FileImage, Loader2 } from "lucide-react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "@/contexts/AuthContext";
import { toast } from "sonner";

const MRIUpload = () => {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string>("");
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [result, setResult] = useState<any>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      setSelectedFile(file);
      
      // Create preview
      const reader = new FileReader();
      reader.onloadend = () => {
        setPreview(reader.result as string);
      };
      reader.readAsDataURL(file);
      
      toast.success("MRI image selected successfully");
    }
  };

  const handleAnalyze = async () => {
    if (!selectedFile) {
      toast.error("Please select an MRI image first");
      return;
    }

    if (!user?.id) {
      toast.error("Please login to upload MRI scans");
      return;
    }

    setIsAnalyzing(true);
    setResult(null);

    const formData = new FormData();
    formData.append("file", selectedFile);
    formData.append("patient_id", user.id.toString());

    try {
      const apiUrl = process.env.REACT_APP_API_URL || "http://localhost:5000";
      const res = await fetch(`${apiUrl}/api/predict`, {
        method: "POST",
        body: formData,
      });

      if (!res.ok) throw new Error("API error");

      const data = await res.json();

      setResult(data);
      toast.success("AI Analysis Complete! Scan saved to your records.");
    } catch (err) {
      toast.error("Failed to analyze MRI. Please ensure the backend is running.");
      console.error(err);
    } finally {
      setIsAnalyzing(false);
    }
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
          <Link to="/patient/dashboard">
            <Button variant="ghost" size="sm">
              <ArrowLeft className="h-4 w-4 mr-2" />
              Back to Dashboard
            </Button>
          </Link>
        </div>
      </nav>

      <div className="container mx-auto px-4 py-8 max-w-4xl">
        <div className="mb-8">
          <h1 className="text-4xl font-bold mb-2">Upload MRI Scan</h1>
          <p className="text-muted-foreground text-lg">Get instant AI-powered spine analysis</p>
        </div>

        <div className="space-y-8">
          <Card className="p-8 border-border/50">
            <h2 className="text-2xl font-semibold mb-4">Upload MRI Image</h2>
            <p className="text-muted-foreground mb-6">Our AI will automatically detect the spine region (Cervical/Lumbar) and analyze for abnormalities using trained deep learning models.</p>
            
            <div className="border-2 border-dashed border-border rounded-lg p-12 text-center hover:border-primary/50 transition-colors">
              <input
                type="file"
                id="mri-upload"
                accept="image/*,.dcm"
                onChange={handleFileChange}
                className="hidden"
              />
              <label htmlFor="mri-upload" className="cursor-pointer">
                {selectedFile ? (
                  <div className="space-y-4">
                    <FileImage className="h-16 w-16 mx-auto text-success" />
                    <div>
                      <p className="font-semibold text-lg">{selectedFile.name}</p>
                      <p className="text-sm text-muted-foreground">Click to change</p>
                    </div>
                    {preview && (
                      <img 
                        src={preview} 
                        alt="Preview" 
                        className="max-w-md mx-auto mt-4 rounded-lg border-2 border-border"
                      />
                    )}
                  </div>
                ) : (
                  <div className="space-y-4">
                    <Upload className="h-16 w-16 mx-auto text-muted-foreground" />
                    <div>
                      <p className="font-semibold text-lg">Drop your MRI here</p>
                      <p className="text-sm text-muted-foreground">
                        or click to browse (JPEG, PNG, DICOM)
                      </p>
                    </div>
                  </div>
                )}
              </label>
            </div>

            <div className="mt-6 flex gap-4">
              <Button
                variant="hero"
                size="lg"
                onClick={handleAnalyze}
                disabled={!selectedFile || isAnalyzing}
                className="flex-1"
              >
                {isAnalyzing ? (
                  <>
                    <Loader2 className="h-5 w-5 mr-2 animate-spin" />
                    Analyzing with AI Models...
                  </>
                ) : (
                  <>
                    <Activity className="h-5 w-5 mr-2" />
                    Analyze MRI
                  </>
                )}
              </Button>
              <Link to="/patient/dashboard">
                <Button variant="outline" size="lg">Cancel</Button>
              </Link>
            </div>
          </Card>

          {/* Real AI Results */}
          {result && (
            <Card className="p-8 border-border/50 animate-in fade-in slide-in-from-bottom-4 duration-500">
              <h2 className="text-2xl font-semibold mb-6">AI Analysis Results</h2>
              
              {/* Image and Heatmap Display */}
              <div className="grid md:grid-cols-2 gap-6 mb-6">
                <div>
                  <h3 className="font-semibold mb-2">Original MRI</h3>
                  <img 
                    src={preview} 
                    alt="MRI Scan" 
                    className="w-full rounded-lg border-2 border-border"
                  />
                </div>
                {result.heatmap_url && (
                  <div>
                    <h3 className="font-semibold mb-2">AI Detection (GRAD-CAM)</h3>
                    <img 
                      src={result.heatmap_url.startsWith('http') ? result.heatmap_url : `http://localhost:5000${result.heatmap_url}`}
                      alt="GRAD-CAM Heatmap" 
                      className="w-full rounded-lg border-2 border-primary"
                    />
                    <p className="text-xs text-muted-foreground mt-2">Red areas indicate regions of interest detected by AI</p>
                  </div>
                )}
              </div>

              <div className="grid md:grid-cols-2 gap-6 mb-6">
                <div className={`p-8 rounded-lg border-4 ${
                  result.prediction === "Abnormal" 
                    ? "bg-red-50 border-red-500" 
                    : "bg-green-50 border-green-500"
                }`}>
                  <div className={`text-5xl font-bold text-center mb-3 ${
                    result.prediction === "Abnormal" ? "text-red-600" : "text-green-600"
                  }`}>
                    {result.prediction === "Abnormal" ? "Abnormal" : "Normal"}
                  </div>
                  <div className={`text-center text-lg font-semibold ${
                    result.prediction === "Abnormal" ? "text-red-700" : "text-green-700"
                  }`}>
                    {result.confidence}% Confidence
                  </div>
                </div>
                <div className="p-6 rounded-lg bg-primary/5 border border-primary/20">
                  <div className="text-sm text-muted-foreground mb-1">Detected Region</div>
                  <div className="text-2xl font-bold text-primary capitalize">
                    {result.region === 'cervical' ? 'Cervical' : result.region === 'lumbar' ? 'Lumbar' : 'Spine'}
                  </div>
                </div>
              </div>

              <div className="p-6 rounded-lg bg-muted/50 mb-6">
                <h3 className="font-semibold text-lg mb-3">AI Analysis Details</h3>
                <div className="space-y-2 text-sm">
                  <p><strong>Scan Region:</strong> {result.region === 'cervical' ? 'Cervical (Neck)' : 'Lumbar (Lower Back)'} Spine</p>
                  <p><strong>Diagnosis:</strong> {result.prediction}</p>
                  <p><strong>Detection Confidence:</strong> {((result.diagnosis_confidence || result.confidence / 100 || 0) * 100).toFixed(1)}%</p>
                  {result.scan_id && <p><strong>Record ID:</strong> #{result.scan_id}</p>}
                  <p><strong>Analysis Time:</strong> {new Date(result.timestamp).toLocaleString()}</p>
                  {result.prediction === "Abnormal" && (
                    <p className="mt-4 text-warning"><strong>⚠️ Recommendation:</strong> This scan shows abnormalities. Please consult with a spine specialist for detailed evaluation and treatment plan.</p>
                  )}
                  {result.prediction === "Normal" && (
                    <p className="mt-4 text-success"><strong>✓ Good News:</strong> No significant abnormalities detected. Continue maintaining good spine health practices.</p>
                  )}
                </div>
              </div>

              <div className="mt-6 flex gap-4">
                <Button 
                  variant="hero" 
                  size="lg" 
                  className="flex-1"
                  onClick={() => navigate('/patient/appointments')}
                >
                  Book Specialist Appointment
                </Button>
                <Button 
                  variant="outline" 
                  size="lg"
                  onClick={() => navigate('/patient/dashboard')}
                >
                  View All Scans
                </Button>
              </div>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
};

export default MRIUpload;