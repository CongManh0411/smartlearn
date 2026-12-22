import {
  Background,
  Controls,
  type Edge,
  MarkerType,
  type Node,
  Position,
  ReactFlow,
} from '@xyflow/react'
import '@xyflow/react/dist/style.css'
import { useMemo } from 'react'

import type { DagEdgeItem, DagNodeItem } from '@/api/learning'
import { formatTopicStatus } from '@/lib/learner-copy'

export interface CourseDagFlowProps {
  nodes: DagNodeItem[]
  edges: DagEdgeItem[]
  onSelectTopic?: (topicId: number, courseId: number) => void
}

const colorStyles: Record<
  DagNodeItem['color'],
  { bg: string; border: string; text: string }
> = {
  green: { bg: '#eafaf1', border: '#169c53', text: '#116b39' },
  yellow: { bg: '#fff6e6', border: '#d97706', text: '#8a4b00' },
  red: { bg: '#fff1f2', border: '#d62839', text: '#9f1239' },
  gray: { bg: '#f5f7fb', border: '#c6d0df', text: '#4a5568' },
}

function computeLayeredPositions(
  dagNodes: DagNodeItem[],
  dagEdges: DagEdgeItem[],
): Map<string, { x: number; y: number }> {
  const depthMap = new Map<string, number>()
  const hasExternal = dagNodes.some((n) => n.is_external)
  for (const n of dagNodes) {
    depthMap.set(n.id, hasExternal ? (n.is_external ? 0 : 1) : 0)
  }

  for (let iter = 0; iter < dagNodes.length; iter++) {
    let changed = false
    for (const e of dagEdges) {
      const srcDepth = depthMap.get(e.source) ?? 0
      const curDepth = depthMap.get(e.target) ?? 0
      if (srcDepth + 1 > curDepth) {
        depthMap.set(e.target, srcDepth + 1)
        changed = true
      }
    }
    if (!changed) break
  }

  const columns = new Map<number, DagNodeItem[]>()
  for (const n of dagNodes) {
    const col = depthMap.get(n.id) ?? 0
    const arr = columns.get(col) ?? []
    arr.push(n)
    columns.set(col, arr)
  }

  const positions = new Map<string, { x: number; y: number }>()
  for (const [col, items] of columns.entries()) {
    items.sort((a, b) => a.topo_rank - b.topo_rank)
    items.forEach((item, idx) => {
      positions.set(item.id, {
        x: col * 265 + 24,
        y: idx * 116 + 20,
      })
    })
  }
  return positions
}

export function CourseDagFlow({
  nodes: rawNodes,
  edges: rawEdges,
  onSelectTopic,
}: CourseDagFlowProps) {
  const { flowNodes, flowEdges } = useMemo(() => {
    const posMap = computeLayeredPositions(rawNodes, rawEdges)

    const flowNodes: Node[] = rawNodes.map((n) => {
      const palette = colorStyles[n.color]
      const status = formatTopicStatus(n.color)
      const pos = posMap.get(n.id) ?? { x: 0, y: 0 }
      return {
        id: n.id,
        position: pos,
        sourcePosition: Position.Right,
        targetPosition: Position.Left,
        data: {
          topicId: n.topic_id,
          courseId: n.course_id,
          label: (
            <div className="text-left">
              <div className="flex items-center justify-between gap-1.5">
                <span className="inline-flex items-center gap-1 font-mono text-xs font-bold">
                  <span>{n.code}</span>
                  {!n.is_external && n.is_optional ? (
                    <span className="rounded bg-indigo-100 px-1.5 py-0.2 font-sans text-[10px] font-semibold text-indigo-700">
                      Mở rộng
                    </span>
                  ) : null}
                </span>
                <span className="text-xs font-semibold">
                  {n.is_external ? 'Khóa trước' : `${status.label} • ${Math.round(n.effective_m)}%`}
                </span>
              </div>
              <p className="mt-1 line-clamp-2 text-xs font-medium leading-snug text-foreground">
                {n.title}
              </p>
            </div>
          ),
        },
        style: {
          width: 225,
          backgroundColor: palette.bg,
          borderColor: !n.is_external && n.is_optional && n.color === 'gray' ? '#6366f1' : palette.border,
          color: palette.text,
          borderWidth: 1.5,
          borderStyle: n.is_external || n.is_optional ? 'dashed' : 'solid',
          borderRadius: 10,
          padding: '10px 12px',
          cursor: onSelectTopic ? 'pointer' : 'default',
        },
      }
    })

    const flowEdges: Edge[] = rawEdges.map((e) => ({
      id: e.id,
      source: e.source,
      target: e.target,
      animated: false,
      style: {
        stroke: e.is_external ? '#d97706' : '#4a5568',
        strokeWidth: 1.75,
        strokeDasharray: e.is_external ? '5 4' : undefined,
      },
      markerEnd: {
        type: MarkerType.ArrowClosed,
        color: e.is_external ? '#d97706' : '#4a5568',
      },
    }))

    return { flowNodes, flowEdges }
  }, [rawNodes, rawEdges, onSelectTopic])

  if (rawNodes.length === 0) {
    return (
      <p className="py-6 text-center text-sm text-muted">
        Khóa học chưa có chương nào trong sơ đồ thứ tự học.
      </p>
    )
  }

  return (
    <div className="h-76 w-full rounded-xl border border-border bg-surface">
      <ReactFlow
        nodes={flowNodes}
        edges={flowEdges}
        fitView
        fitViewOptions={{ padding: 0.18 }}
        nodesDraggable={false}
        nodesConnectable={false}
        elementsSelectable={Boolean(onSelectTopic)}
        onNodeClick={(_, node) => {
          const data = node.data as { topicId?: number; courseId?: number }
          if (onSelectTopic && data.topicId && data.courseId) {
            onSelectTopic(data.topicId, data.courseId)
          }
        }}
        proOptions={{ hideAttribution: true }}
      >
        <Background gap={18} size={1} color="#dfe5ef" />
        <Controls showInteractive={false} />
      </ReactFlow>
    </div>
  )
}
