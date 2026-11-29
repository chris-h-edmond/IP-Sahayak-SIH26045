import type { ButtonHTMLAttributes } from "react";
import { cn } from "@/lib/utils";

type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: "primary" | "secondary";
  size?: "default" | "small";
};

export function Button({ variant = "primary", size = "default", className, ...props }: ButtonProps) {
  return <button className={cn("button", variant === "primary" ? "button-dark" : "button-light", size === "small" && "button-small", className)} {...props} />;
}
