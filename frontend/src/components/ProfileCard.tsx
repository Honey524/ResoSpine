import React, { useState, useEffect } from 'react';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { useAuth } from '@/contexts/AuthContext';
import { Dialog, DialogContent, DialogHeader, DialogFooter, DialogTitle, DialogDescription, DialogClose } from '@/components/ui/dialog';
import { Input } from '@/components/ui/input';

type Props = {
  compact?: boolean;
};

const ProfileCard: React.FC<Props> = ({ compact = false }) => {
  const { user, updateProfile } = useAuth();
  const [editing, setEditing] = useState(false);
  const [name, setName] = useState(user?.name || '');
  const [specialization, setSpecialization] = useState(user?.specialization || '');
  const [phone, setPhone] = useState(user?.phone || '');
  const [dob, setDob] = useState((user as any)?.date_of_birth || '');
  const [saving, setSaving] = useState(false);
  const [open, setOpen] = useState(false);
  const [notifOpen, setNotifOpen] = useState(false);
  const [unreadCount, setUnreadCount] = useState<number>(0);
  const [messages, setMessages] = useState<any[]>([]);

  useEffect(() => {
    const fetchNotifs = async () => {
      if (!user?.id) return;
      try {
        const res = await fetch('http://localhost:5000/api/notifications', {
          headers: {
            ...(localStorage.getItem('accessToken') && { Authorization: `Bearer ${localStorage.getItem('accessToken')}` })
          }
        });
        const data = await res.json();
        if (data.success) {
          setUnreadCount(data.unread_count || 0);
          setMessages(data.messages || []);
        }
      } catch (err) {
        console.error('Failed to fetch notifications', err);
      }
    };
    fetchNotifs();
  }, [user?.id]);

  useEffect(() => {
    const markRead = async () => {
      if (!notifOpen) return;
      try {
        // mark unread messages as read
        const unread = messages.filter(m => !m.is_read);
        await Promise.all(unread.map(m => fetch(`http://localhost:5000/api/notifications/${m.id}/read`, {
          method: 'PUT',
          headers: {
            'Content-Type': 'application/json',
            ...(localStorage.getItem('accessToken') && { Authorization: `Bearer ${localStorage.getItem('accessToken')}` })
          }
        })));
        // update local state
        setMessages(prev => prev.map(m => ({ ...m, is_read: true })));
        setUnreadCount(0);
      } catch (err) {
        console.error('Failed to mark notifications read', err);
      }
    };
    markRead();
  }, [notifOpen]);

  const save = async () => {
    try {
      await updateProfile?.({ name, specialization });
      setEditing(false);
    } catch (err) {
      console.error('Failed to update profile', err);
    }
  };

  if (compact) {
    return (
      <>
        <div className="flex items-center gap-3">
          <button className="relative" onClick={() => setNotifOpen(true)} aria-label="Notifications">
            <svg className="h-6 w-6 text-muted-foreground" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V4a2 2 0 10-4 0v1.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9"></path></svg>
            {unreadCount > 0 && (
              <span className="absolute -top-1 -right-2 inline-flex items-center justify-center px-1.5 py-0.5 text-xs font-bold leading-none text-white bg-red-600 rounded-full">{unreadCount}</span>
            )}
          </button>

          <button className="flex items-center gap-3" onClick={() => setOpen(true)}>
            <div className="h-9 w-9 rounded-full bg-primary/10 flex items-center justify-center text-sm font-medium">{(user?.name || 'D').charAt(0)}</div>
            <div className="hidden md:block text-right">
              <div className="text-sm font-medium">{user?.name}</div>
              <div className="text-xs text-muted-foreground">{user?.specialization || 'Specialist'}</div>
            </div>
          </button>
        </div>

        <Dialog open={open} onOpenChange={setOpen}>
          <DialogContent>
          <DialogHeader>
            <DialogTitle>Profile</DialogTitle>
            <DialogDescription>View and edit your profile details</DialogDescription>
          </DialogHeader>

          <div className="space-y-3">
            <div>
              <label className="text-xs text-muted-foreground">Name</label>
              <Input value={name} onChange={e => setName(e.target.value)} />
            </div>
            <div>
              <label className="text-xs text-muted-foreground">Email</label>
              <Input value={user?.email || ''} disabled />
            </div>
            <div>
              <label className="text-xs text-muted-foreground">Phone</label>
              <Input value={phone} onChange={e => setPhone(e.target.value)} />
            </div>
            <div>
              <label className="text-xs text-muted-foreground">Date of birth</label>
              <Input type="date" value={dob} onChange={e => setDob(e.target.value)} />
            </div>
            <div>
              <label className="text-xs text-muted-foreground">Specialization</label>
              <Input value={specialization} onChange={e => setSpecialization(e.target.value)} />
            </div>
          </div>

          <DialogFooter>
            <div className="flex gap-2">
              <DialogClose asChild>
                <Button variant="ghost">Cancel</Button>
              </DialogClose>
              <Button onClick={async () => {
                setSaving(true);
                try {
                  const payload: any = { name, specialization, phone };
                  if (dob) payload.date_of_birth = dob;
                  await updateProfile?.(payload);
                } catch (err) {
                  console.error(err);
                } finally {
                  setSaving(false);
                  setOpen(false);
                }
              }} disabled={saving}>
                {saving ? 'Saving...' : 'Save'}
              </Button>
            </div>
          </DialogFooter>
        </DialogContent>
        </Dialog>

        <Dialog open={notifOpen} onOpenChange={setNotifOpen}>
          <DialogContent>
            <DialogHeader>
              <DialogTitle>Notifications</DialogTitle>
              <DialogDescription>Your recent notifications</DialogDescription>
            </DialogHeader>
            <div className="space-y-3 max-h-60 overflow-auto">
              {messages.length === 0 ? (
                <div className="text-sm text-muted-foreground">No notifications.</div>
              ) : (
                messages.map(msg => (
                  <div key={msg.id} className={`p-2 border rounded ${msg.is_read ? 'bg-white' : 'bg-primary/5'}`}>
                    <div className="text-sm">{msg.message}</div>
                    <div className="text-xs text-muted-foreground">{new Date(msg.created_at).toLocaleString()}</div>
                  </div>
                ))
              )}
            </div>
            <DialogFooter>
              <div className="flex gap-2">
                <DialogClose asChild>
                  <Button variant="ghost">Close</Button>
                </DialogClose>
              </div>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      </>
    );
  }

  return (
    <Card className="p-4 sm:p-5 lg:p-6">
      <div className="flex items-start justify-between">
        <div>
          <div className="font-semibold text-sm sm:text-base">Profile</div>
          {!editing ? (
            <div className="mt-2">
              <div className="text-sm font-medium">{user?.name}</div>
              <div className="text-xs text-muted-foreground">{user?.specialization || 'Specialist'}</div>
            </div>
          ) : (
            <div className="mt-2 space-y-2">
              <input className="w-full p-2 border rounded" value={name} onChange={e => setName(e.target.value)} />
              <input className="w-full p-2 border rounded" value={specialization} onChange={e => setSpecialization(e.target.value)} />
            </div>
          )}
        </div>
        <div className="ml-4">
          {editing ? (
            <div className="space-x-2">
              <Button size="sm" onClick={save}>Save</Button>
              <Button size="sm" variant="ghost" onClick={() => setEditing(false)}>Cancel</Button>
            </div>
          ) : (
            <Button size="sm" onClick={() => setEditing(true)}>Edit</Button>
          )}
        </div>
      </div>
    </Card>
  );
};

export default ProfileCard;
