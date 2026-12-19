import { Component, type ReactNode } from 'react'

export function Failure({ message }: { message: string }) {
  return (
    <div className="notice" role="alert">
      <p>{message}</p>
      <button type="button" onClick={() => window.location.reload()}>Reload</button>
    </div>
  )
}

export class ErrorBoundary extends Component<{ children: ReactNode }, { failed: boolean }> {
  state = { failed: false }

  static getDerivedStateFromError() {
    return { failed: true }
  }

  render() {
    return this.state.failed ? <Failure message="The tapri could not open. Please reload the page." /> : this.props.children
  }
}
