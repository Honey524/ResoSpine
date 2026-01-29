import React, { useEffect, useState, useCallback } from 'react';
import { toast } from 'sonner';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { useAuth } from '@/contexts/AuthContext';

interface Appointment {
  id: number;
  patient_name: string;
  date: string;
  time: string;
  status: string;
}

type Props = {
  inline?: boolean;
};

const ManageSchedule: React.FC<Props> = ({ inline = false }) => {
  const { user } = useAuth();
  const [appointments, setAppointments] = useState<Appointment[]>([]);
  const [loading, setLoading] = useState(true);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [tempDate, setTempDate] = useState<string>('');
  const [tempTime, setTempTime] = useState<string>('');
  const [savingId, setSavingId] = useState<number | null>(null);

  const fetchAppointments = useCallback(async () => {
    if (!user?.id) return;
    setLoading(true);
    try {
      const res = await fetch(`http://localhost:5000/api/appointments?user_id=${user.id}&role=doctor`);
      const data = await res.json();
      if (data.success) setAppointments(data.appointments || []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  }, [user?.id]);

  const to24Hour = (timeStr: string) => {
    if (!timeStr) return '';
    // If already HH:MM (24h), return as-is
    if (/^\d{2}:\d{2}$/.test(timeStr)) return timeStr;
    // Try parsing formats like '02:30 PM'
    const m = timeStr.match(/(\d{1,2}):(\d{2})\s*(AM|PM)?/i);
    if (!m) return '';
    let hh = parseInt(m[1], 10);
    const mm = m[2];
    const ampm = (m[3] || '').toUpperCase();
    if (ampm === 'PM' && hh < 12) hh += 12;
    if (ampm === 'AM' && hh === 12) hh = 0;
    return `${hh.toString().padStart(2, '0')}:${mm}`;
  };

  const toDisplayTime = (timeStr: string) => {
    if (!timeStr) return '';
    // If already in AM/PM format like '02:30 PM', return as-is
    if (/AM|PM/i.test(timeStr)) return timeStr;
    // assume HH:MM 24h
    const m = timeStr.match(/(\d{2}):(\d{2})/);
    if (!m) return timeStr;
    let hh = parseInt(m[1], 10);
    const mm = m[2];
    const ampm = hh >= 12 ? 'PM' : 'AM';
    hh = hh % 12 || 12;
    return `${hh.toString().padStart(2, '0')}:${mm} ${ampm}`;
  };

  useEffect(() => {
    fetchAppointments();
  }, [fetchAppointments]);

  if (inline) {
    return (
      <Card className="p-4">
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-semibold">Manage Schedule</h3>
          <Button size="sm" variant="outline" onClick={fetchAppointments}>Refresh</Button>
        </div>
        {loading ? (
          <div>Loading appointments...</div>
        ) : appointments.length === 0 ? (
          <div>No appointments found.</div>
        ) : (
          <div className="space-y-3">
            {appointments.map(appt => (
              <div key={appt.id} className="p-3 border rounded">
                {editingId === appt.id ? (
                  <div className="space-y-3">
                    <div className="flex items-center justify-between">
                      <div>
                        <div className="font-semibold">{appt.patient_name}</div>
                        <div className="text-xs text-muted-foreground">Currently: {new Date(appt.date).toDateString()} @ {appt.time}</div>
                      </div>
                    </div>
                    <div className="grid grid-cols-2 gap-2">
                      <div>
                        <label className="text-xs text-muted-foreground">Date</label>
                        <input type="date" className="w-full p-2 border rounded" value={tempDate} onChange={e => setTempDate(e.target.value)} />
                      </div>
                      <div>
                        <label className="text-xs text-muted-foreground">Time</label>
                        <input type="time" className="w-full p-2 border rounded" value={tempTime} onChange={e => setTempTime(e.target.value)} />
                      </div>
                    </div>
                    <div className="flex gap-2">
                      <Button size="sm" variant="ghost" onClick={() => { setEditingId(null); setTempDate(''); setTempTime(''); }}>Cancel</Button>
                      <Button size="sm" onClick={async () => {
                        setSavingId(appt.id);
                        try {
                          const payload = { date: tempDate || appt.date, time: tempTime || to24Hour(appt.time) };
                          const res = await fetch(`http://localhost:5000/api/appointments/${appt.id}`, {
                            method: 'PUT',
                            headers: {
                              'Content-Type': 'application/json',
                              ...(localStorage.getItem('accessToken') && { Authorization: `Bearer ${localStorage.getItem('accessToken')}` }),
                            },
                            body: JSON.stringify(payload),
                          });
                          const result = await res.json();
                          if (!res.ok) throw new Error(result.error || 'Failed to reschedule');
                          // update local state (format displayed time)
                          const updatedTime = toDisplayTime((payload.time && payload.time.length > 0) ? payload.time : appt.time);
                          setAppointments(prev => prev.map(a => a.id === appt.id ? { ...a, date: payload.date, time: updatedTime } : a));
                          toast.success('Appointment rescheduled');
                          setEditingId(null);
                          setTempDate('');
                          setTempTime('');
                        } catch (err) {
                          console.error(err);
                          toast.error((err as Error).message || 'Failed to reschedule');
                        } finally {
                          setSavingId(null);
                        }
                      }} disabled={savingId === appt.id}>{savingId === appt.id ? 'Saving...' : 'Save'}</Button>
                    </div>
                  </div>
                ) : (
                  <div className="flex items-center justify-between">
                    <div>
                      <div className="font-semibold">{appt.patient_name}</div>
                      <div className="text-xs text-muted-foreground">{new Date(appt.date).toDateString()} @ {appt.time}</div>
                    </div>
                    <div className="flex items-center gap-2">
                      <Button size="sm" variant="outline">View</Button>
                      <Button size="sm" onClick={() => { setEditingId(appt.id); setTempDate(appt.date); setTempTime(to24Hour(appt.time)); }}>Reschedule</Button>
                    </div>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </Card>
    );
  }

  return (
    <div className="container mx-auto px-4 py-6">
      <h1 className="text-2xl font-bold mb-4">Manage Schedule</h1>
      <Card className="p-4">
        {loading ? (
          <div>Loading appointments...</div>
        ) : appointments.length === 0 ? (
          <div>No appointments found.</div>
        ) : (
          <div className="space-y-3">
            {appointments.map(appt => (
              <div key={appt.id} className="p-3 border rounded">
                {editingId === appt.id ? (
                  <div className="space-y-3">
                    <div className="flex items-center justify-between">
                      <div>
                        <div className="font-semibold">{appt.patient_name}</div>
                        <div className="text-xs text-muted-foreground">Currently: {new Date(appt.date).toDateString()} @ {appt.time}</div>
                      </div>
                    </div>
                    <div className="grid grid-cols-2 gap-2">
                      <div>
                        <label className="text-xs text-muted-foreground">Date</label>
                        <input type="date" className="w-full p-2 border rounded" value={tempDate} onChange={e => setTempDate(e.target.value)} />
                      </div>
                      <div>
                        <label className="text-xs text-muted-foreground">Time</label>
                        <input type="time" className="w-full p-2 border rounded" value={tempTime} onChange={e => setTempTime(e.target.value)} />
                      </div>
                    </div>
                    <div className="flex gap-2">
                      <Button size="sm" variant="ghost" onClick={() => { setEditingId(null); setTempDate(''); setTempTime(''); }}>Cancel</Button>
                      <Button size="sm" onClick={async () => {
                        setSavingId(appt.id);
                        try {
                          const payload = { date: tempDate || appt.date, time: tempTime || to24Hour(appt.time) };
                          const res = await fetch(`http://localhost:5000/api/appointments/${appt.id}`, {
                            method: 'PUT',
                            headers: {
                              'Content-Type': 'application/json',
                              ...(localStorage.getItem('accessToken') && { Authorization: `Bearer ${localStorage.getItem('accessToken')}` }),
                            },
                            body: JSON.stringify(payload),
                          });
                          const result = await res.json();
                          if (!res.ok) throw new Error(result.error || 'Failed to reschedule');
                          const updatedTime = toDisplayTime((payload.time && payload.time.length > 0) ? payload.time : appt.time);
                          setAppointments(prev => prev.map(a => a.id === appt.id ? { ...a, date: payload.date, time: updatedTime } : a));
                          toast.success('Appointment rescheduled');
                          setEditingId(null);
                          setTempDate('');
                          setTempTime('');
                        } catch (err) {
                          console.error(err);
                          toast.error((err as Error).message || 'Failed to reschedule');
                        } finally {
                          setSavingId(null);
                        }
                      }} disabled={savingId === appt.id}>{savingId === appt.id ? 'Saving...' : 'Save'}</Button>
                    </div>
                  </div>
                ) : (
                  <div className="flex items-center justify-between">
                    <div>
                      <div className="font-semibold">{appt.patient_name}</div>
                      <div className="text-xs text-muted-foreground">{new Date(appt.date).toDateString()} @ {appt.time}</div>
                    </div>
                    <div className="flex items-center gap-2">
                      <Button size="sm" variant="outline">View</Button>
                      <Button size="sm" onClick={() => { setEditingId(appt.id); setTempDate(appt.date); setTempTime(to24Hour(appt.time)); }}>Reschedule</Button>
                    </div>
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </Card>
    </div>
  );
};

export default ManageSchedule;
