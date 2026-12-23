import { useFrame } from '@react-three/fiber'
import { useEffect, useMemo, useRef } from 'react'
import { DoubleSide, InstancedMesh, Matrix4, MeshBasicMaterial, type Group, type Mesh } from 'three'
import { GAP, STOPS, stopAt } from '../../config/ride'
import { useShape, useSharedMap } from './files'
import { baseOf, PIECE, tunnelAfter, tunnelFrom, tunnelTo, way } from './way'

const LONG = Math.ceil(GAP / PIECE) + 8

/** The lit tunnels between cities. It grows longer while the next city is still on its way, and runs right through one that failed. */
export function Tunnels() {
  const map = useSharedMap('tunnel')
  const source = useShape('tunnel').getObjectByName('tunnel') as Mesh
  const pieces = useMemo(() => {
    const pieces = new InstancedMesh(source.geometry, new MeshBasicMaterial({ map, side: DoubleSide, toneMapped: false, fog: false }), LONG)
    source.updateMatrix()
    const move = new Matrix4()
    for (let i = 0; i < LONG; i++) pieces.setMatrixAt(i, move.makeTranslation(0, 0, -i * PIECE).multiply(source.matrix))
    pieces.frustumCulled = false
    return pieces
  }, [source, map])
  useEffect(() => () => { pieces.dispose() }, [pieces])
  const holder = useRef<Group>(null)
  useFrame(() => {
    let i = Math.floor((way.d + 60 - stopAt(0)) / GAP)
    if (i > 0 && way.d < tunnelTo(i - 1) + 6) i--
    // A city that failed is passed underground, in the tunnel before it. For the first city that is one from nowhere, -1
    if (way.failed.has(i)) i--
    const g = holder.current!
    g.visible = tunnelAfter(i) || i === -1
    if (!g.visible) return
    const from = tunnelFrom(i), missing = way.failed.has(i + 1)
    pieces.count = missing ? Math.min(LONG, Math.round(((i + 2 < STOPS.length ? tunnelTo(i + 1) : stopAt(i + 1) + 120) - from) / PIECE)) : way.waiting ? Math.min(LONG, 14) : Math.round((tunnelTo(i) - from) / PIECE)
    g.position.set(0, (missing ? way.height : baseOf(i + 1)) - 0.02, -from + (way.waited % PIECE))
  })
  return (
    <group ref={holder}>
      <primitive object={pieces} />
    </group>
  )
}
