import * as React from "react"

export interface CardProps extends React.HTMLAttributes<HTMLDivElement> { }

const Card = React.forwardRef<HTMLDivElement, CardProps>(({ className, ...props }, ref) => {
  return (
    <div
      ref={ref}
      className={`bg-card border border-color p-4 rounded-lg shadow-md ${className || ""}`}
      {...props}
    />
  )
})
Card.displayName = "Card"
export { Card }
