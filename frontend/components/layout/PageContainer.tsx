import { Navbar } from "./Navbar";
import { Footer } from "./Footer";

interface PageContainerProps {
  children: React.ReactNode;
  className?: string;
}

export function PageContainer({ children, className }: PageContainerProps) {
  return (
    <div className={className}>
      <Navbar />
      <main className="flex-1">{children}</main>
      <Footer />
    </div>
  );
}

export function MarketingPageContainer({ children, className }: PageContainerProps) {
  return (
    <div className={className}>
      <Navbar />
      <main className="flex-1">{children}</main>
      <Footer />
    </div>
  );
}