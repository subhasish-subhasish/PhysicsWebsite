import { useState } from 'react'

type User = {id:number; email:string; full_name:string; role:string; education_level:string}
type Props = { onAuthenticated: (token:string,user:User)=>void }

export default function AuthPanel({onAuthenticated}:Props) {
  const [mode,setMode] = useState<'login'|'register'>('login')
  const [email,setEmail] = useState('')
  const [password,setPassword] = useState('')
  const [name,setName] = useState('')
  const [level,setLevel] = useState('school')
  const [error,setError] = useState('')
  const [busy,setBusy] = useState(false)

  async function submit(e:React.FormEvent) {
    e.preventDefault(); setError(''); setBusy(true)
    try {
      const response = await fetch(`/api/auth/${mode==='login'?'login':'register'}`, {
        method:'POST', headers:{'Content-Type':'application/json'},
        body:JSON.stringify(mode==='login'?{email,password}:{email,password,full_name:name,education_level:level})
      })
      const data = await response.json()
      if(!response.ok) throw new Error(data.detail || 'Unable to authenticate')
      onAuthenticated(data.access_token,data.user)
    } catch(err:any) { setError(err.message || 'Request failed') }
    finally { setBusy(false) }
  }
  return <section className="auth-panel">
    <div className="eyebrow muted">YOUR PHYSICS WORKSPACE</div>
    <h2>{mode==='login'?'Welcome back':'Create your PhysicsLab account'}</h2>
    <p>One account for every stage of your physics journey.</p>
    <form onSubmit={submit} className="auth-form">
      {mode==='register' && <>
        <label>Full name<input required minLength={2} value={name} onChange={e=>setName(e.target.value)}/></label>
        <label>Learning level<select value={level} onChange={e=>setLevel(e.target.value)}>
          <option value="school">School (Class 9–12)</option><option value="undergraduate">Undergraduate</option>
          <option value="postgraduate">Postgraduate</option><option value="research">Research / PhD</option>
          <option value="competitive">Competitive exams</option>
        </select></label>
      </>}
      <label>Email<input type="email" required value={email} onChange={e=>setEmail(e.target.value)}/></label>
      <label>Password<input type="password" required minLength={mode==='register'?12:1} value={password} onChange={e=>setPassword(e.target.value)}/></label>
      {mode==='register'&&<small>Use at least 12 characters. Use a unique password.</small>}
      {error&&<p className="error">{error}</p>}
      <button className="primary" disabled={busy}>{busy?'Please wait…':mode==='login'?'Sign in':'Create account'}</button>
    </form>
    <button className="auth-switch" onClick={()=>{setMode(mode==='login'?'register':'login');setError('')}}>
      {mode==='login'?'New to PhysicsLab? Create an account':'Already registered? Sign in'}
    </button>
  </section>
}
