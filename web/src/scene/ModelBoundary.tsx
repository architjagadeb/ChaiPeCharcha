import { Component, type ReactNode } from 'react'

interface Props { onError: () => void; children: ReactNode }

/** Stops a model that fails to load or render from taking the page down with it. */
export class ModelBoundary extends Component<Props, { failed: boolean }> {
  state = { failed: false }

  static getDerivedStateFromError() {
    return { failed: true }
  }

  componentDidCatch(error: Error) {
    console.warn('Modi model failed, using the placeholder instead:', error.message)
    this.props.onError()
  }

  render() {
    return this.state.failed ? null : this.props.children
  }
}
