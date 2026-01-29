import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Activity, Brain, Calendar, FileText, Shield, Stethoscope } from "lucide-react";
import { Link } from "react-router-dom";

const Index = () => {
  return (
    <div className="min-h-screen bg-gradient-to-br from-background via-muted to-secondary/20">
      {/* Navigation */}
      <nav className="border-b border-border/40 bg-card/80 backdrop-blur-sm sticky top-0 z-50">
        <div className="container mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Activity className="h-8 w-8 text-primary" />
            <span className="text-2xl font-bold bg-gradient-to-r from-primary to-accent bg-clip-text text-transparent">
              ResoSpine
            </span>
          </div>
          <div className="flex items-center gap-4">
            <Link to="/auth">
              <Button variant="ghost">Login</Button>
            </Link>
            <Link to="/auth">
              <Button variant="hero">Get Started</Button>
            </Link>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="container mx-auto px-4 py-20">
        <div className="grid lg:grid-cols-2 gap-12 items-center">
          <div className="space-y-6">
            <div className="inline-block">
              <span className="px-4 py-2 bg-primary/10 text-primary rounded-full text-sm font-medium border border-primary/20">
                AI-Powered Spine Analysis
              </span>
            </div>
            <h1 className="text-5xl lg:text-6xl font-bold leading-tight">
              Advanced{" "}
              <span className="bg-gradient-to-r from-primary to-accent bg-clip-text text-transparent">
                Spinal MRI
              </span>{" "}
              Analysis
            </h1>
            <p className="text-xl text-muted-foreground leading-relaxed">
              Harness the power of AI to analyze lumbar and cervical spine MRI scans. Get instant, 
              accurate diagnoses and connect with specialized doctors for personalized care.
            </p>
            <div className="flex flex-wrap gap-4">
              <Link to="/auth">
                <Button variant="hero" size="lg" className="text-lg">
                  Start Analysis
                </Button>
              </Link>
              <Button variant="outline" size="lg" className="text-lg">
                Learn More
              </Button>
            </div>
            <div className="flex items-center gap-8 pt-4">
              <div>
                <div className="text-3xl font-bold text-primary">98%</div>
                <div className="text-sm text-muted-foreground">Accuracy Rate</div>
              </div>
              <div>
                <div className="text-3xl font-bold text-primary">50K+</div>
                <div className="text-sm text-muted-foreground">Scans Analyzed</div>
              </div>
              <div>
                <div className="text-3xl font-bold text-primary">500+</div>
                <div className="text-sm text-muted-foreground">Doctors</div>
              </div>
            </div>
          </div>
          <div className="relative">
            <div className="absolute inset-0 bg-gradient-to-br from-primary/20 to-accent/20 rounded-3xl blur-3xl" />
            <div className="relative rounded-3xl shadow-2xl border border-border/50 bg-gradient-to-br from-card to-muted/20 h-96 flex items-center justify-center">
              <Brain className="h-32 w-32 text-primary/30" />
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="container mx-auto px-4 py-20">
        <div className="text-center mb-16">
          <h2 className="text-4xl font-bold mb-4">Comprehensive Spine Care Platform</h2>
          <p className="text-xl text-muted-foreground max-w-2xl mx-auto">
            Everything you need for accurate diagnosis and effective treatment planning
          </p>
        </div>
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
          <Card className="p-6 hover:shadow-lg transition-all border-border/50 bg-gradient-to-br from-card to-muted/20">
            <div className="h-12 w-12 rounded-lg bg-primary/10 flex items-center justify-center mb-4">
              <Brain className="h-6 w-6 text-primary" />
            </div>
            <h3 className="text-xl font-semibold mb-2">AI-Powered Analysis</h3>
            <p className="text-muted-foreground">
              Advanced machine learning algorithms analyze your MRI scans to detect abnormalities 
              with exceptional accuracy in seconds.
            </p>
          </Card>
          <Card className="p-6 hover:shadow-lg transition-all border-border/50 bg-gradient-to-br from-card to-muted/20">
            <div className="h-12 w-12 rounded-lg bg-accent/10 flex items-center justify-center mb-4">
              <Stethoscope className="h-6 w-6 text-accent" />
            </div>
            <h3 className="text-xl font-semibold mb-2">Expert Doctors</h3>
            <p className="text-muted-foreground">
              Connect with specialized spine doctors for consultations, second opinions, 
              and personalized treatment plans.
            </p>
          </Card>
          <Card className="p-6 hover:shadow-lg transition-all border-border/50 bg-gradient-to-br from-card to-muted/20">
            <div className="h-12 w-12 rounded-lg bg-success/10 flex items-center justify-center mb-4">
              <Calendar className="h-6 w-6 text-success" />
            </div>
            <h3 className="text-xl font-semibold mb-2">Easy Appointments</h3>
            <p className="text-muted-foreground">
              Book appointments with top spine specialists based on your symptoms, 
              location, and preferred time slots.
            </p>
          </Card>
          <Card className="p-6 hover:shadow-lg transition-all border-border/50 bg-gradient-to-br from-card to-muted/20">
            <div className="h-12 w-12 rounded-lg bg-warning/10 flex items-center justify-center mb-4">
              <FileText className="h-6 w-6 text-warning" />
            </div>
            <h3 className="text-xl font-semibold mb-2">Medical History</h3>
            <p className="text-muted-foreground">
              Keep all your MRI reports, diagnoses, and treatment plans organized 
              in one secure, accessible location.
            </p>
          </Card>
          <Card className="p-6 hover:shadow-lg transition-all border-border/50 bg-gradient-to-br from-card to-muted/20">
            <div className="h-12 w-12 rounded-lg bg-primary/10 flex items-center justify-center mb-4">
              <Activity className="h-6 w-6 text-primary" />
            </div>
            <h3 className="text-xl font-semibold mb-2">Treatment Guidance</h3>
            <p className="text-muted-foreground">
              Get immediate AI-powered treatment suggestions, exercises, and general 
              care recommendations based on your condition.
            </p>
          </Card>
          <Card className="p-6 hover:shadow-lg transition-all border-border/50 bg-gradient-to-br from-card to-muted/20">
            <div className="h-12 w-12 rounded-lg bg-success/10 flex items-center justify-center mb-4">
              <Shield className="h-6 w-6 text-success" />
            </div>
            <h3 className="text-xl font-semibold mb-2">Secure & Private</h3>
            <p className="text-muted-foreground">
              Your medical data is encrypted and protected with industry-standard 
              security protocols. Your privacy is our priority.
            </p>
          </Card>
        </div>
      </section>

      {/* CTA Section */}
      <section className="container mx-auto px-4 py-20">
        <Card className="p-12 text-center bg-gradient-to-br from-primary via-primary-glow to-accent text-primary-foreground border-0">
          <h2 className="text-4xl font-bold mb-4">Ready to Get Started?</h2>
          <p className="text-xl mb-8 opacity-90 max-w-2xl mx-auto">
            Join thousands of patients and doctors using ResoSpine for accurate spine analysis
          </p>
          <Link to="/auth">
            <Button size="lg" variant="outline" className="bg-background text-primary hover:bg-background/90 text-lg">
              Create Your Account
            </Button>
          </Link>
        </Card>
      </section>

      {/* Footer */}
      <footer className="border-t border-border/40 bg-card/50 backdrop-blur-sm">
        <div className="container mx-auto px-4 py-8">
          <div className="flex flex-col md:flex-row justify-between items-center gap-4">
            <div className="flex items-center gap-2">
              <Activity className="h-6 w-6 text-primary" />
              <span className="font-semibold text-foreground">ResoSpine</span>
            </div>
            <p className="text-sm text-muted-foreground">
              © 2025 ResoSpine. Advanced AI-powered spine analysis platform.
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default Index;
