// Read-only prerequisites for the planned Windows development environment.
import { spawnSync } from 'node:child_process'

function probe(command, args, accept = Boolean) {
  const r = spawnSync(command, args, { encoding: 'utf8', timeout: 15000 })
  const value = r.stdout?.trim()
  const ok = r.status === 0 && accept(value)
  console.log(ok ? 'PASS' : 'BLOCKED', command, ...args, value || r.error?.code || 'unavailable')
  return ok
}

const checks = [
  probe('git', ['--version']),
  probe(process.execPath, ['--version'], v => /^v24\./.test(v)),
  probe('cmd.exe', ['/d', '/c', 'npm.cmd --version']),
  probe('python', ['--version'], v => /^Python 3\.1[1-5]\./.test(v)) ||
    probe('py', ['--version'], v => /^Python 3\.1[1-5]\./.test(v)),
  probe('docker', ['--version']),
  probe('docker', ['compose', 'version']),
  probe('docker', ['info', '--format', '{{.ServerVersion}} {{.OSType}}'], v => v.endsWith(' linux'))
]
if (checks.includes(false)) process.exitCode = 1
