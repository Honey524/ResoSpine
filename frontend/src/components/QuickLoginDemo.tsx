import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { useAuth } from "@/contexts/AuthContext";
import { User, Stethoscope } from "lucide-react";

export const QuickLoginDemo = () => {
  const { login } = useAuth();

  const handleQuickLogin = async (email: string, password: string) => {
    try {
      await login(email, password);
    } catch (error) {
      console.error('Quick login failed:', error);
    }
  };

  return (
    <Card className="p-4 mt-4 bg-muted/50 border-dashed">
      <div className="text-sm font-medium mb-3 text-center">Demo Accounts - Quick Login</div>
      <div className="grid grid-cols-2 gap-3">
        <Button
          variant="outline"
          size="sm"
          onClick={() => handleQuickLogin('patient@resospine.com', 'patient123')}
          className="flex items-center gap-2"
        >
          <User className="h-4 w-4" />
          <div className="text-left">
            <div className="text-xs font-medium">Patient</div>
            <div className="text-[10px] text-muted-foreground">John Doe</div>
          </div>
        </Button>
        <Button
          variant="outline"
          size="sm"
          onClick={() => handleQuickLogin('doctor@resospine.com', 'doctor123')}
          className="flex items-center gap-2"
        >
          <Stethoscope className="h-4 w-4" />
          <div className="text-left">
            <div className="text-xs font-medium">Doctor</div>
            <div className="text-[10px] text-muted-foreground">Dr. Sarah Johnson</div>
          </div>
        </Button>
      </div>
    </Card>
  );
};
