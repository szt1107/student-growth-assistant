import { Button } from './ui/controls.js'

function elapsed(session, now) {
  const seconds = session?.accumulated_seconds || 0
  return session?.status === 'running' && session.segment_started_at
    ? seconds + Math.max(0, Math.floor((now - Date.parse(session.segment_started_at)) / 1000)) : seconds
}

function format(seconds) {
  const minutes = Math.floor(seconds / 60)
  return `${String(Math.floor(minutes / 60)).padStart(2, '0')}:${String(minutes % 60).padStart(2, '0')}:${String(seconds % 60).padStart(2, '0')}`
}

export default function WorkTimer({ session, taskStatus, now, pending, onAction }) {
  const editable = taskStatus === 'todo'
  const active = session && session.status !== 'stopped'
  if (!editable && !active) return null
  return <div className="work-timer-row">{session ? <>
    <strong>{format(elapsed(session, now))}</strong>
    <span>{session.status === 'running' ? '正在计时' : session.status === 'paused' ? '已暂停' : '已结束，可手动记录'}</span>
    {editable && session.status === 'running' && <Button className="button subtle" disabled={pending} onClick={() => onAction('pause')}>暂停</Button>}
    {editable && session.status === 'paused' && <Button className="button subtle" disabled={pending} onClick={() => onAction('resume')}>继续</Button>}
    {active && <Button className="button subtle" disabled={pending} onClick={() => onAction('finish')}>{editable ? '结束计时并填写反馈' : '结束计时'}</Button>}
  </> : null}
    {editable && !active && <Button className="button subtle" disabled={pending} onClick={() => onAction('start')}>{session ? '再次开始计时' : '可选：开始计时'}</Button>}
  </div>
}
