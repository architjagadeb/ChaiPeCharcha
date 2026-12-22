import { Component, type ReactNode } from 'react'
import { arrived } from './loading'

interface Props { onError: () => void; name?: string; /** What the loading screen calls it, if it waits for it. */ part?: string; children: ReactNode }

/** Stops a model that fails to load or render from taking the page down with it. */
export class ModelBoundary extends Component<Props, { failed: boolean }> {
  state = { failed: false }

  static getDerivedStateFromError() {
    return { failed: true }
  }

  componentDidCatch(error: Error) {
    console.warn(`${this.props.name ?? 'Modi'} model failed, using the placeholder instead:`, error.message)
    if (this.props.part) arrived(this.props.part)
    this.props.onError()
  }

  render() {
    return this.state.failed ? null : this.props.children
  }
}
