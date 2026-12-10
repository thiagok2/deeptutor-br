"use client";

import { use } from "react";

import { FichaPage } from "@/features/edutrilha/identidade/FichaPage";

export default function Page({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  return <FichaPage userId={id} />;
}
