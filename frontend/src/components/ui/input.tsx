import * as React from "react"

export interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> { }

const Input = React.forwardRef<HTMLInputElement, InputProps>(({ className, ...props }, ref) => {
  return (
    <input
      ref={ref}
      className={`w-full rounded-md px-3 py-2 border border-color bg-card text-card-foreground focus:outline-none focus:ring-2 focus:ring-color-ring ${className || ""}`}
      {...props}
    />
  )
})
Input.displayName = "Input"
export { Input }
