import * as React from "react"
import { cn } from "@/lib/utils"

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "primary" | "secondary" | "ghost"
  size?: "default" | "compact"
}

const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant = "primary", size = "default", ...props }, ref) => {
    return (
      <button
        ref={ref}
        className={cn(
          "inline-flex items-center justify-center rounded-md text-sm font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent focus-visible:ring-offset-2 disabled:opacity-50",
          variant === "primary" && "bg-accent text-white hover:bg-accent/90",
          variant === "secondary" && "border border-border bg-surface hover:bg-surface-2",
          variant === "ghost" && "hover:bg-surface-2 text-text-muted hover:text-text",
          size === "default" && "h-9 px-4 py-2",
          size === "compact" && "h-8 px-3 text-xs",
          className
        )}
        {...props}
      />
    )
  }
)
Button.displayName = "Button"

export { Button }
