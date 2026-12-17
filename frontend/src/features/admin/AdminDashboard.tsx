import { useEffect, useState } from 'react'

type Stats = {users:number;active_users:number;questions:number;published_questions:number;tests:number;attempts:number}
type Props = { token:string }

export default function AdminDashboard({token}:Props) {
  const [stats,setStats]=useState<Stats|null>(null)
  const [users,setUsers]=useState<any[]>([])
  const [error,setError]=useState('')
  useEffect(()=>{
    const headers={Authorization:`Bearer ${token}`}
    Promise.all([fetch('/api/admin/overview',{headers}),fetch('/api/admin/users?limit=12',{headers})])
      .then(async ([a,b])=>{
        if(!a.ok||!b.ok) throw new Error('Admin permission required or session expired')
        setStats(await a.json()); setUsers(await b.json())
      }).catch(e=>setError(e.message))
  },[token])
  if(error)return <div className="admin-panel"><h2>Administration unavailable</h2><p>{error}</p></div>
  if(!stats)return <div className="admin-panel">Loading administration data…</div>
  const cards=[['Registered users',stats.users],['Active users',stats.active_users],
    ['Question bank',stats.questions],['Published questions',stats.published_questions],
    ['Mock tests',stats.tests],['Test attempts',stats.attempts]]
  return <section className="admin-panel">
    <div className="eyebrow muted">PLATFORM MANAGEMENT</div><h1>Admin dashboard</h1>
    <p>Monitor the learning platform and manage its content.</p>
    <div className="admin-stats">{cards.map(([label,value])=><article><small>{label}</small><b>{value}</b></article>)}</div>
    <h3>Recently registered users</h3>
    <div className="admin-table"><div className="admin-row admin-head"><span>Name</span><span>Email</span><span>Role</span><span>Status</span></div>
      {users.map(u=><div className="admin-row"><span>{u.full_name}</span><span>{u.email}</span><span>{u.role}</span><span>{u.is_active?'Active':'Disabled'}</span></div>)}
    </div>
    <p className="admin-note">Question publishing and audit-log APIs are available to authorized administrators. Add editorial workflows before opening content creation to a larger team.</p>
  </section>
}
