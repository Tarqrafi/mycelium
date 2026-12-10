export const name = 'example-tool'
export const inject = ['tools']

export function apply(ctx) {
  ctx.tools.register({
    name: 'example_tool',
    description: 'Return a fixed example value.',
    parameters: {
      type: 'object',
      additionalProperties: false,
      properties: {},
    },
    output: {
      schema: {
        type: 'object',
        additionalProperties: false,
        properties: { ok: { type: 'boolean' } },
        required: ['ok'],
      },
      render: (_args, value) => [{ type: 'text', text: String(value.ok) }],
    },
    async execute() {
      return { ok: true }
    },
  })
}
