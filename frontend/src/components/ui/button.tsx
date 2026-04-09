import * as React from "react"

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "default" | "secondary" | "destructive"
}

const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(({ className, variant = "default", ...props }, ref) => {
  const base = "px-4 py-2 rounded-md shadow-sm font-medium transition disabled:opacity-50 disabled:pointer-events-none"
  const variantClasses = {
    default: "bg-primary text-primary-foreground hover:opacity-95",
    secondary: "bg-secondary text-secondary-foreground hover:opacity-95",
    destructive: "bg-destructive text-destructive-foreground hover:opacity-95",
  }
  const cls = `${base} ${variantClasses[variant]} ${className || ""}`
  return (
    <button
      ref={ref}
      className={cls}
      {...props}
    />
  )
})
Button.displayName = "Button"
export { Button }
