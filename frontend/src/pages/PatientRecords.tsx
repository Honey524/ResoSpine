import React, { useState } from 'react';
import { Card } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import { useAuth } from '@/contexts/AuthContext';
import { Link } from 'react-router-dom';

interface PatientResult {
  patient_id: number;
  patient_name: string;
  patient_email?: string;
  recent_appointments?: any[];
}

type Props = {
  inline?: boolean;
};

const PatientRecords: React.FC<Props> = ({ inline = false }) => {
  const { user } = useAuth();
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<PatientResult[]>([]);
  const [loading, setLoading] = useState(false);

  const search = async () => {
    if (!query.trim()) return;
    setLoading(true);
    try {
      const res = await fetch(`/api/appointments/search?query=${encodeURIComponent(query)}&doctor_id=${user?.id}`);
      const data = await res.json();
      if (data.success) setResults(data.results || []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  if (inline) {
    return (
      <Card className="p-4">
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-semibold">Patient Records</h3>
          <div className="flex items-center gap-2">
            <Input value={query} onChange={e => setQuery(e.target.value)} placeholder="Search patient by name" />
            <Button onClick={search}>Search</Button>
          </div>
        </div>

        <div className="space-y-3">
          {loading ? (
            <Card className="p-4">Searching...</Card>
          ) : results.length === 0 ? (
            <Card className="p-4">No patients found. Try searching by full or partial name.</Card>
          ) : (
            results.map(p => (
              <Card key={p.patient_id} className="p-4 flex items-center justify-between">
                <div>
                  <div className="font-semibold">{p.patient_name}</div>
                  <div className="text-xs text-muted-foreground">{p.patient_email}</div>
                </div>
                <div className="flex items-center gap-2">
                  <Link to={`/doctor/patient/${p.patient_id}`}>
                    <Button size="sm">Open</Button>
                  </Link>
                  <Button size="sm" variant="ghost">Notes</Button>
                </div>
              </Card>
            ))
          )}
        </div>
      </Card>
    );
  }

  return (
    <div className="container mx-auto px-4 py-6">
      <h1 className="text-2xl font-bold mb-4">Patient Records</h1>
      <Card className="p-4 mb-4">
        <div className="flex gap-2">
          <Input value={query} onChange={e => setQuery(e.target.value)} placeholder="Search patient by name" />
          <Button onClick={search}>Search</Button>
        </div>
      </Card>

      <div className="space-y-3">
        {loading ? (
          <Card className="p-4">Searching...</Card>
        ) : results.length === 0 ? (
          <Card className="p-4">No patients found. Try searching by full or partial name.</Card>
        ) : (
          results.map(p => (
            <Card key={p.patient_id} className="p-4 flex items-center justify-between">
              <div>
                <div className="font-semibold">{p.patient_name}</div>
                <div className="text-xs text-muted-foreground">{p.patient_email}</div>
              </div>
              <div className="flex items-center gap-2">
                <Link to={`/doctor/patient/${p.patient_id}`}>
                  <Button size="sm">Open</Button>
                </Link>
                <Button size="sm" variant="ghost">Notes</Button>
              </div>
            </Card>
          ))
        )}
      </div>
    </div>
  );
};

export default PatientRecords;
