"use client";

/**
 * Listagem de parceiros em dois blocos (spec 20261226-1738, D6): "Professor",
 * com o card do upstream, e "Gestor da rede", com cards menores.
 */
import type { ReactNode } from "react";
import Link from "next/link";
import { useTranslation } from "react-i18next";

import { pageGridClass } from "@/components/layout/FeaturePage";
import PartnerAvatar from "@/components/partners/PartnerAvatar";
import type { PartnerInfo } from "@/lib/partners-api";

import { nomeCurto } from "./nome";
import { TITULO_DO_GRUPO, separarPorGrupo } from "./ParceirosAgrupados";
import { BotaoLigar, StatusDoParceiro } from "./StatusDoParceiro";

export function ListaDeParceiros({
  partners,
  onRunningChange,
  cardDoProfessor,
}: {
  partners: PartnerInfo[];
  onRunningChange: (partnerId: string, running: boolean) => void;
  cardDoProfessor: (partner: PartnerInfo) => ReactNode;
}) {
  const { t } = useTranslation();
  const blocos = separarPorGrupo(partners);
  const comTitulo = blocos.length > 1;
  return (
    <div className="flex flex-col gap-6">
      {blocos.map((bloco) => (
        <section key={bloco.grupo} aria-label={t(TITULO_DO_GRUPO[bloco.grupo])}>
          {comTitulo ? (
            <h2 className="mb-2.5 text-[12px] font-medium text-[var(--muted-foreground)]">
              {t(TITULO_DO_GRUPO[bloco.grupo])}
            </h2>
          ) : null}
          {bloco.grupo === "professor" ? (
            <div className={pageGridClass(2)}>{bloco.itens.map(cardDoProfessor)}</div>
          ) : (
            <div className={pageGridClass(3)}>
              {bloco.itens.map((partner) => (
                <CardCompacto
                  key={partner.partner_id}
                  partner={partner}
                  onRunningChange={onRunningChange}
                />
              ))}
            </div>
          )}
        </section>
      ))}
    </div>
  );
}

export function CardCompacto({
  partner,
  onRunningChange,
}: {
  partner: PartnerInfo;
  onRunningChange: (partnerId: string, running: boolean) => void;
}) {
  return (
    <Link
      href={`/partners/${encodeURIComponent(partner.partner_id)}`}
      title={partner.name}
      className="group flex items-center gap-2.5 rounded-xl border border-[var(--border)] px-3 py-2.5 text-left transition-colors hover:border-[var(--ring)]"
    >
      <PartnerAvatar
        name={partner.name}
        emoji={partner.emoji}
        color={partner.color}
        image={partner.avatar}
        size={32}
      />
      <div className="min-w-0 flex-1">
        <div className="flex items-center gap-2">
          <span className="truncate text-[13.5px] font-medium text-[var(--foreground)]">
            {nomeCurto(partner.name)}
          </span>
          <StatusDoParceiro running={partner.running} />
        </div>
        {partner.description ? (
          <p className="truncate text-[11.5px] text-[var(--muted-foreground)]">
            {partner.description}
          </p>
        ) : null}
      </div>
      <BotaoLigar
        partnerId={partner.partner_id}
        running={partner.running}
        canManage={partner.can_manage}
        onChange={(running) => onRunningChange(partner.partner_id, running)}
      />
    </Link>
  );
}
