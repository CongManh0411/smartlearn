import {
  Background,
  type Connection,
  Controls,
  type Edge,
  MarkerType,
  type Node,
  Position,
  ReactFlow,
} from '@xyflow/react'
import '@xyflow/react/dist/style.css'
import { useMemo } from 'react'

import type { InstructorCourseDetailData } from '@/api/instructor'

export interface InstructorDagEditorProps {
  dag: InstructorCourseDetailData['dag']
  onConnectTopics: (sourceTopicId: number, targetTopicId: number) => void
  onDeleteEdge: (edgeId: number, label: string) => void
}

function layoutOrderNodes(
  rawNodes: InstructorCourseDetailData['dag']['nodes'],
  rawEdges: InstructorCourseDetailData['dag']['edges'],
): Map<string, { x: number; y: number }> {
  const depthMap = new Map<string, number>()
  const hasExt = rawNodes.some((n) => n.is_external)
  for (const n of rawNodes) {
    depthMap.set(n.id, hasExt ? (n.is_external ? 0 : 1) : 0)
  }
  for (let i = 0; i < rawNodes.length; i++) {
    let changed = false
    for (const e of rawEdges) {
      const sd = depthMap.get(e.source) ?? 0
      const td = depthMap.get(e.target) ?? 0
      if (sd + 1 > td) {
        depthMap.set(e.target, sd + 1)
        changed = true
      }
    }
    if (!changed) break
  }

  const cols = new Map<number, InstructorCourseDetailData['dag']['nodes']>()
  for (const n of rawNodes) {
    const c = depthMap.get(n.id) ?? 0
    const list = cols.get(c) ?? []
    list.push(n)
    cols.set(c, list)
  }

  const out = new Map<string, { x: number; y: number }>()
  for (const [col, items] of cols.entries()) {
    items.sort((a, b) => a.topo_rank - b.topo_rank)
    items.forEach((item, idx) => {
      out.set(item.id, { x: col * 265 + 24, y: idx * 114 + 24 })
    })
  }
  return out
}

export function InstructorDagEditor({
  dag,
  onConnectTopics,
  onDeleteEdge,
}: InstructorDagEditorProps) {
  const { nodes, edges } = useMemo(() => {
    const posMap = layoutOrderNodes(dag.nodes, dag.edges)
    const nodeCodeMap = new Map(dag.nodes.map((n) => [n.id, n.code]))

    const nodes: Node[] = dag.nodes.map((n) => ({
      id: n.id,
      position: posMap.get(n.id) ?? { x: 0, y: 0 },
      sourcePosition: Position.Right,
      targetPosition: Position.Left,
      data: {
        label: (
          <div className="text-left">
            <div className="flex items-center justify-between gap-1.5">
              <span className="font-mono text-xs font-bold">{n.code}</span>
              <span className="text-xs font-medium text-muted">
                {n.is_external ? 'Khóa trước' : `Bước ${n.topo_rank}`}
              </span>
            </div>
            <p className="mt-1 line-clamp-2 text-xs font-medium text-foreground">{n.title}</p>
          </div>
        ),
      },
      style: {
        width: 220,
        backgroundColor: n.is_external ? '#fff6e6' : '#eef1ff',
        borderColor: n.is_external ? '#d97706' : '#3b49df',
        color: n.is_external ? '#8a4b00' : '#232d99',
        borderWidth: 1.5,
        borderStyle: n.is_external ? 'dashed' : 'solid',
        borderRadius: 10,
        padding: '10px 12px',
      },
    }))

    const edges: Edge[] = dag.edges.map((e) => ({
      id: e.id,
      source: e.source,
      target: e.target,
      data: {
        edgeId: e.edge_id,
        label: `${nodeCodeMap.get(e.source) ?? e.source} → ${nodeCodeMap.get(e.target) ?? e.target}`,
      },
      style: {
        stroke: e.is_external ? '#d97706' : '#3b49df',
        strokeWidth: 2,
        strokeDasharray: e.is_external ? '5 4' : undefined,
        cursor: 'pointer',
      },
      markerEnd: {
        type: MarkerType.ArrowClosed,
        color: e.is_external ? '#d97706' : '#3b49df',
      },
    }))

    return { nodes, edges }
  }, [dag.edges, dag.nodes])

  const handleConnect = (connection: Connection) => {
    if (!connection.source || !connection.target) return
    const srcId = Number(connection.source)
    const dstId = Number(connection.target)
    if (Number.isFinite(srcId) && Number.isFinite(dstId)) {
      onConnectTopics(srcId, dstId)
    }
  }

  if (dag.nodes.length === 0) {
    return (
      <p className="py-8 text-center text-sm text-muted">
        Chưa có chương nào. Hãy thêm chương đầu tiên để thiết lập thứ tự học trước – sau.
      </p>
    )
  }

  return (
    <div className="space-y-2.5">
      <div className="h-80 w-full rounded-xl border border-border bg-surface">
        <ReactFlow
          nodes={nodes}
          edges={edges}
          fitView
          fitViewOptions={{ padding: 0.2 }}
          onConnect={handleConnect}
          onEdgeClick={(_, edge) => {
            const d = edge.data as { edgeId?: number; label?: string }
            if (d?.edgeId) {
              onDeleteEdge(d.edgeId, d.label ?? '')
            }
          }}
          proOptions={{ hideAttribution: true }}
        >
          <Background gap={18} size={1} color="#dfe5ef" />
          <Controls />
        </ReactFlow>
      </div>
      <p className="text-sm text-muted">
        Kéo từ chấm tròn bên phải chương học trước sang chấm tròn bên trái chương học sau để nối mũi tên; nhấn vào mũi tên để gỡ liên kết.
      </p>
    </div>
  )
}
