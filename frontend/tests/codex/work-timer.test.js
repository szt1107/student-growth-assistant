import test from 'node:test'
import assert from 'node:assert/strict'
import React from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { loadJsx } from './load-jsx.js'

test('stopped tasks offer a new timer and legacy terminal tasks retain a stop control', async () => {
  const { default: WorkTimer } = await loadJsx(new URL('../../src/codex/WorkTimer.jsx', import.meta.url))
  const render = (taskStatus, status) => renderToStaticMarkup(React.createElement(WorkTimer, {
    taskStatus, session: status ? { status, accumulated_seconds: 65 } : null,
    now: 0, pending: false, onAction: () => {},
  }))
  assert.match(render('todo', 'stopped'), /再次开始计时/)
  assert.match(render('todo', null), /开始计时/)
  assert.match(render('done', 'running'), /结束计时/)
  assert.doesNotMatch(render('done', 'running'), /暂停|继续|再次开始/)
  assert.match(render('cancelled', 'paused'), /结束计时/)
  assert.doesNotMatch(render('done', 'stopped'), /<button/)
  assert.match(render('todo', 'running'), /暂停/)
  assert.match(render('todo', 'paused'), /继续/)
})
