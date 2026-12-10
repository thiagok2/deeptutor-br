import { CapabilityAccessProvider } from "@/components/access/CapabilityAccessContext";
import CapabilityGate from "@/components/access/CapabilityGate";
import { ProtegeRotaDeAdmin } from "@/features/edutrilha/SoAdmin"; // fork (EduTrilha)

/** Settings owns its navigation, independently of the conversation sidebar. */
export default function SettingsRouteLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <CapabilityAccessProvider>
      <ProtegeRotaDeAdmin>
        <CapabilityGate>{children}</CapabilityGate>
      </ProtegeRotaDeAdmin>
    </CapabilityAccessProvider>
  );
}
