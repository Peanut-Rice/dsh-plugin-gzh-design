/**
 * GZH design — 把 `assets/gzh-design/SKILL.md` 注册进 DSH 技能目录。
 *
 * 只做一件事：让「公众号排版助手」这个 skill 出现在目录里、可被模型按需加载。
 * 排版流程、六套主题组件库、校验脚本都在资产目录内，由 SKILL.md 驱动。
 */

import { readFile } from 'node:fs/promises'
import { join, sep } from 'node:path'
import { fileURLToPath } from 'node:url'

/** Cordis 插件标识。 */
export const name = 'gzh-design'
/** 依赖技能注册表。 */
export const inject = ['skills']

const SKILL_ID = 'gzh-design'
const PROVIDER = 'gzh-design'
/** 低于用户/项目目录（100–500），让用户自己的同名 skill 优先。 */
const RANK = 600

const assetRoot = fileURLToPath(new URL('./assets/', import.meta.url))

const FRONTMATTER = /^---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|$)/u

/**
 * 解析 SKILL.md 的 frontmatter。只取流程需要的 `description`，
 * 因此不引入 YAML 依赖，避免 bundle 声明额外依赖。
 */
function parseSkill(raw, path) {
  const match = FRONTMATTER.exec(raw)
  if (!match) throw new Error(`gzh-design: ${path} has no YAML frontmatter`)
  let description = ''
  for (const line of match[1].split(/\r?\n/u)) {
    const pair = /^description\s*:\s*(.*)$/u.exec(line)
    if (pair) description = pair[1].trim().replace(/^['"]|['"]$/gu, '')
  }
  if (description.length === 0) throw new Error(`gzh-design: ${path} has no description`)
  return { description, content: raw.slice(match[0].length).trim() }
}

/** 缺失路径要等文件出现，其他读取错误（如占用）可重试。 */
function persistentFailure(error) {
  const code = error instanceof Error && 'code' in error ? error.code : undefined
  return code === 'ENOENT' || code === 'ENOTDIR'
}

export function apply(ctx) {
  const skillDir = join(assetRoot, SKILL_ID)
  const skillFile = join(skillDir, 'SKILL.md')
  let reported = ''

  async function readSkill(signal) {
    let raw
    try {
      raw = await readFile(skillFile, { encoding: 'utf8', signal })
    } catch (error) {
      if (signal?.aborted === true) throw error
      return { kind: 'failed', error, persistent: persistentFailure(error) }
    }
    try {
      return { kind: 'loaded', ...parseSkill(raw, skillFile) }
    } catch (error) {
      return { kind: 'failed', error, persistent: true }
    }
  }

  function warn(error) {
    const failure = String(error)
    if (reported !== failure) {
      reported = failure
      ctx.logger.warn(`gzh-design: skill "${SKILL_ID}" is unavailable: ${failure}`)
    }
  }

  ctx.skills.registerProvider(control => ({
    name: PROVIDER,
    async list(options) {
      const read = await readSkill(options.signal)
      if (read.kind === 'failed') {
        warn(read.error)
        return { candidates: [], complete: read.persistent }
      }
      reported = ''
      return {
        candidates: [{
          name: SKILL_ID,
          description: read.description,
          invocation: { modelInvocable: true, userInvocable: true },
          provider: PROVIDER,
          source: 'bundled',
          rank: RANK,
          resourceBase: { kind: 'directory', path: skillDir.split(sep).join('/') },
          locator: skillFile,
        }],
        complete: true,
      }
    },
    async get(candidate, options) {
      const { rank: _rank, locator: _locator, ...summary } = candidate
      const read = await readSkill(options.signal)
      if (read.kind === 'failed') {
        warn(read.error)
        if (!read.persistent) throw read.error
        control.invalidate()
        return undefined
      }
      return { ...summary, content: read.content }
    },
  }))
}
