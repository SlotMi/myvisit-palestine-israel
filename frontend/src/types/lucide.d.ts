declare module "lucide-react" {
  import type { ComponentType, SVGProps } from "react";
  export type LucideProps = SVGProps<SVGSVGElement> & {
    size?: string | number;
    strokeWidth?: string | number;
  };
  const IconComponent: ComponentType<LucideProps>;
  export const Plus: typeof IconComponent;
  export const Users: typeof IconComponent;
  export const Activity: typeof IconComponent;
  export const CheckCircle2: typeof IconComponent;
  export const Globe: typeof IconComponent;
  export const Terminal: typeof IconComponent;
  export const Settings: typeof IconComponent;
  export const RefreshCw: typeof IconComponent;
  export const Trash2: typeof IconComponent;
  export const Info: typeof IconComponent;
  export const Upload: typeof IconComponent;
  export const X: typeof IconComponent;
  export const ShieldCheck: typeof IconComponent;
  export const ExternalLink: typeof IconComponent;
  export const Play: typeof IconComponent;
  export const Square: typeof IconComponent;
  export const Zap: typeof IconComponent;
  export const AlertCircle: typeof IconComponent;
}
