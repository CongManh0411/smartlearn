import ReactMarkdown from 'react-markdown'
import rehypeHighlight from 'rehype-highlight'
import rehypeSanitize, { defaultSchema } from 'rehype-sanitize'
import remarkGfm from 'remark-gfm'

import { cn } from '@/lib/utils'

const sanitizeSchema = {
  ...defaultSchema,
  attributes: {
    ...defaultSchema.attributes,
    code: [...(defaultSchema.attributes?.code ?? []), ['className']],
    span: [...(defaultSchema.attributes?.span ?? []), ['className']],
  },
}

export interface MarkdownContentProps {
  content: string
  className?: string
  inline?: boolean
}

export function MarkdownContent({ content, className, inline = false }: MarkdownContentProps) {
  if (inline) {
    return (
      <span className={cn('sl-prose-inline', className)}>
        <ReactMarkdown
          remarkPlugins={[remarkGfm]}
          rehypePlugins={[[rehypeSanitize, sanitizeSchema], rehypeHighlight]}
          components={{
            p: ({ children }) => <span className="inline">{children}</span>,
          }}
        >
          {content}
        </ReactMarkdown>
      </span>
    )
  }

  return (
    <div className={cn('sl-prose', className)}>
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        rehypePlugins={[[rehypeSanitize, sanitizeSchema], rehypeHighlight]}
      >
        {content}
      </ReactMarkdown>
    </div>
  )
}
