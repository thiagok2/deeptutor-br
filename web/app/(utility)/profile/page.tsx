"use client";

import { FeaturePage, PageHeader } from '@/components/layout/FeaturePage'
import { useCallback, useEffect, useRef, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { createElement } from "react";
import { ArrowLeft, ImageUp, KeyRound, Lock, LogOut, ShieldCheck, Trash2 } from "lucide-react";
import { useTranslation } from "react-i18next";
import { fetchAuthStatus, logout } from "@/lib/auth";
import {
  changeOwnPassword,
  getProfile,
  GRADE_OPTIONS,
  removeAvatarImage,
  setAvatarMarker,
  updateProfileFields,
  uploadAvatarImage,
  type ProfileInfo,
} from "@/lib/profile-api";
import {
  AVATAR_COLOR_NAMES,
  AVATAR_COLORS,
  AVATAR_ICON_NAMES,
  AVATAR_ICONS,
  fallbackAvatarFor,
  UserAvatar,
} from "@/components/UserAvatar";
import { displayName } from "@/features/edutrilha/display-name";
import { parseAvatarMarker } from "@/lib/avatar";
import { formatDate, type Language } from "@/lib/datetime";
import { normalizeLanguage } from "@/i18n/languages";
import { accountRoleLabelKey } from "@/lib/account-role";

const AVATAR_OUTPUT_SIZE = 256;
// Decoding a huge photo just to throw away most pixels wastes memory; the
// server enforces its own 1 MB cap on the (much smaller) cropped result.
const MAX_SOURCE_BYTES = 20 * 1024 * 1024;

/** Center-crop to a square and downscale; canvas re-encode also strips EXIF. */
async function cropToSquareBlob(file: File): Promise<Blob> {
  let source: CanvasImageSource;
  let width: number;
  let height: number;
  try {
    const bitmap = await createImageBitmap(file, {
      imageOrientation: "from-image",
    });
    source = bitmap;
    width = bitmap.width;
    height = bitmap.height;
  } catch {
    // Older Safari: fall back to decoding via an <img> element.
    const url = URL.createObjectURL(file);
    try {
      const image = await new Promise<HTMLImageElement>((resolve, reject) => {
        const el = new Image();
        el.onload = () => resolve(el);
        el.onerror = () => reject(new Error("Could not decode image"));
        el.src = url;
      });
      source = image;
      width = image.naturalWidth;
      height = image.naturalHeight;
    } finally {
      URL.revokeObjectURL(url);
    }
  }
  if (!width || !height) throw new Error("Could not decode image");

  const side = Math.min(width, height);
  const canvas = document.createElement("canvas");
  canvas.width = AVATAR_OUTPUT_SIZE;
  canvas.height = AVATAR_OUTPUT_SIZE;
  const ctx = canvas.getContext("2d");
  if (!ctx) throw new Error("Could not decode image");
  ctx.drawImage(
    source,
    (width - side) / 2,
    (height - side) / 2,
    side,
    side,
    0,
    0,
    AVATAR_OUTPUT_SIZE,
    AVATAR_OUTPUT_SIZE,
  );
  // Release the decoder/GPU memory now instead of waiting for GC.
  if (typeof ImageBitmap !== "undefined" && source instanceof ImageBitmap) {
    source.close();
  }

  const toBlob = (type: string, quality?: number) =>
    new Promise<Blob | null>((resolve) =>
      canvas.toBlob(resolve, type, quality),
    );
  // WebP keeps avatars tiny; browsers without a WebP encoder return null.
  const blob =
    (await toBlob("image/webp", 0.85)) ?? (await toBlob("image/png"));
  if (!blob) throw new Error("Could not encode image");
  return blob;
}

export default function ProfilePage() {
  const router = useRouter();
  const { t, i18n } = useTranslation();
  const [profile, setProfile] = useState<ProfileInfo | null>(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  // Password form lives beside the avatar card; kept separate from `busy` so
  // a slow avatar upload never blocks a password change and vice versa.
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [passwordBusy, setPasswordBusy] = useState(false);
  const [passwordNotice, setPasswordNotice] = useState<string | null>(null);
  const [passwordError, setPasswordError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  // Extended profile fields — local draft state, saved together via one
  // button (unlike avatar, which applies immediately on click).
  const [fullName, setFullName] = useState("");
  const [bio, setBio] = useState("");
  const [grade, setGrade] = useState("");
  const [birthDate, setBirthDate] = useState("");
  const [savingFields, setSavingFields] = useState(false);
  const [fieldsError, setFieldsError] = useState<string | null>(null);
  const [fieldsSaved, setFieldsSaved] = useState(false);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      const status = await fetchAuthStatus();
      if (cancelled) return;
      if (!status?.enabled) {
        router.replace("/");
        return;
      }
      if (!status.authenticated) {
        router.replace("/login");
        return;
      }
      try {
        const info = await getProfile();
        if (!cancelled) {
          setProfile(info);
          setFullName(info.full_name ?? "");
          setBio(info.bio ?? "");
          setGrade(info.grade ?? "");
          setBirthDate(info.birth_date ?? "");
        }
      } catch {
        if (!cancelled) setError(t("Failed to load profile"));
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [router, t]);

  const applyMarker = useCallback(async (marker: string) => {
    setBusy(true);
    setError(null);
    try {
      const saved = await setAvatarMarker(marker);
      setProfile((prev) => (prev ? { ...prev, avatar: saved } : prev));
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setBusy(false);
    }
  }, []);

  const handleUpload = useCallback(
    async (file: File) => {
      setBusy(true);
      setError(null);
      try {
        if (file.size > MAX_SOURCE_BYTES) {
          throw new Error(t("Image is too large"));
        }
        const blob = await cropToSquareBlob(file);
        const marker = await uploadAvatarImage(blob);
        setProfile((prev) => (prev ? { ...prev, avatar: marker } : prev));
      } catch (err) {
        setError(err instanceof Error ? err.message : String(err));
      } finally {
        setBusy(false);
        if (fileInputRef.current) fileInputRef.current.value = "";
      }
    },
    [t],
  );

  const handleRemoveImage = useCallback(async () => {
    setBusy(true);
    setError(null);
    try {
      await removeAvatarImage();
      setProfile((prev) => (prev ? { ...prev, avatar: "" } : prev));
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setBusy(false);
    }
  }, []);

  const fieldsDirty =
    !!profile &&
    (fullName !== (profile.full_name ?? "") ||
      bio !== (profile.bio ?? "") ||
      grade !== (profile.grade ?? "") ||
      birthDate !== (profile.birth_date ?? ""));

  const handleSaveFields = useCallback(async () => {
    setSavingFields(true);
    setFieldsError(null);
    setFieldsSaved(false);
    try {
      const updated = await updateProfileFields({
        full_name: fullName,
        bio,
        grade,
        birth_date: birthDate,
      });
      setProfile(updated);
      setFieldsSaved(true);
    } catch (err) {
      setFieldsError(err instanceof Error ? err.message : String(err));
    } finally {
      setSavingFields(false);
    }
  }, [fullName, bio, grade, birthDate]);

  const handleSignOut = useCallback(async () => {
    await logout();
    router.replace("/login");
  }, [router]);

  const handleChangePassword = useCallback(async () => {
    setPasswordNotice(null);
    setPasswordError(null);
    if (newPassword.length < 8) {
      setPasswordError(t("Password must be at least 8 characters"));
      return;
    }
    if (newPassword !== confirmPassword) {
      setPasswordError(t("Passwords do not match"));
      return;
    }
    setPasswordBusy(true);
    try {
      await changeOwnPassword(currentPassword, newPassword);
      setCurrentPassword("");
      setNewPassword("");
      setConfirmPassword("");
      setPasswordNotice(t("Password updated"));
      setProfile((previous) => previous ? { ...previous, must_change_password: false } : previous);
    } catch (err) {
      const message = err instanceof Error ? err.message : String(err);
      // Map the two server messages we translate; anything else is a surprise
      // and should surface verbatim rather than be swallowed.
      if (message === "Current password is incorrect") {
        setPasswordError(t("Current password is incorrect"));
      } else {
        setPasswordError(message || t("Failed to change password"));
      }
    } finally {
      setPasswordBusy(false);
    }
  }, [confirmPassword, currentPassword, newPassword, t]);

  const descriptor = parseAvatarMarker(profile?.avatar);
  const hasImage = descriptor.kind === "image";
  const fallback = fallbackAvatarFor(profile?.username ?? "");
  const selectedIcon =
    descriptor.kind === "icon"
      ? descriptor.icon
      : hasImage
        ? null
        : fallback.icon;
  const selectedColor =
    descriptor.kind === "icon"
      ? descriptor.color
      : hasImage
        ? null
        : fallback.color;
  const isAdmin = profile?.role === "admin";
  const lang: Language = normalizeLanguage(i18n.language);
  const joinedDate = profile?.created_at ? new Date(profile.created_at) : null;
  const joined =
    joinedDate && !Number.isNaN(joinedDate.getTime())
      ? formatDate(joinedDate, lang)
      : null;

  return (
    <FeaturePage>
        {/* Header */}
        <div>
          <Link
            href="/"
            className="mb-4 inline-flex items-center gap-1.5 text-sm text-[var(--muted-foreground)] hover:text-[var(--foreground)] transition-colors"
          >
            <ArrowLeft size={16} />
            {t("Back")}
          </Link>
          <PageHeader title={t("My profile")} description={t("View your account and personalize your avatar")} />
        </div>

        {error && (
          <div className="mb-4 rounded-lg border border-red-500/30 bg-red-500/10 px-4 py-3 text-sm text-red-600 dark:text-red-400">
            {error}
          </div>
        )}

        {loading ? (
          <div className="flex items-center justify-center rounded-2xl border border-[var(--border)] bg-[var(--card)] py-16 text-sm text-[var(--muted-foreground)] shadow-sm">
            {t("Loading…")}
          </div>
        ) : !profile ? null : (
          <>
            {/* Account card */}
            <div className="rounded-2xl border border-[var(--border)] bg-[var(--card)] p-6 shadow-sm">
              <div className="flex items-center gap-5">
                <UserAvatar
                  username={displayName(profile)}
                  userId={profile.id}
                  avatar={profile.avatar}
                  role={profile.role}
                  size={72}
                />
                <div className="min-w-0">
                  <div className="flex items-center gap-2.5">
                    <span className="truncate text-lg font-semibold text-[var(--foreground)]">
                      {displayName(profile)}
                    </span>
                    <span
                      className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[11px] font-medium ${
                        isAdmin
                          ? "bg-amber-500/15 text-amber-600 dark:text-amber-400"
                          : "bg-[var(--muted)]/70 text-[var(--muted-foreground)]"
                      }`}
                    >
                      {isAdmin && <ShieldCheck size={11} strokeWidth={2} />}
                      {isAdmin ? t("Administrator") : t(accountRoleLabelKey(profile.role))}
                    </span>
                  </div>
                  {joined && (
                    <p className="mt-1 text-sm text-[var(--muted-foreground)]">
                      {t("Joined")}: {joined}
                    </p>
                  )}
                </div>
              </div>
              <Link
                href="/session-handoff"
                className="mt-5 inline-flex items-center gap-1.5 rounded-lg border border-[var(--border)] px-3 py-1.5 text-sm text-[var(--foreground)] transition-colors hover:bg-[var(--background)]/60"
              >
                <KeyRound size={14} />
                {t("Public device sign-in")}
              </Link>
            </div>

            {/* Personal information card */}
            <div className="mt-4 rounded-2xl border border-[var(--border)] bg-[var(--card)] p-6 shadow-sm">
              <h2 className="text-sm font-semibold text-[var(--foreground)]">
                {t("Personal information")}
              </h2>

              {fieldsError && (
                <div className="mt-3 rounded-lg border border-red-500/30 bg-red-500/10 px-3 py-2 text-sm text-red-600 dark:text-red-400">
                  {fieldsError}
                </div>
              )}

              <div className="mt-4 grid gap-4 sm:grid-cols-2">
                <label className="block sm:col-span-2">
                  <span className="mb-1 block text-xs font-medium uppercase tracking-wider text-[var(--muted-foreground)]">
                    {t("Full name")}
                  </span>
                  <input
                    type="text"
                    value={fullName}
                    onChange={(e) => {
                      setFullName(e.target.value);
                      setFieldsSaved(false);
                    }}
                    maxLength={100}
                    disabled={savingFields}
                    className="w-full rounded-lg border border-[var(--border)] bg-[var(--background)] px-3 py-1.5 text-sm text-[var(--foreground)] outline-none focus:border-[var(--primary)] disabled:opacity-50"
                  />
                </label>

                <label className="block">
                  <span className="mb-1 block text-xs font-medium uppercase tracking-wider text-[var(--muted-foreground)]">
                    {t("Grade / Year")}
                  </span>
                  <select
                    value={grade}
                    onChange={(e) => {
                      setGrade(e.target.value);
                      setFieldsSaved(false);
                    }}
                    disabled={savingFields}
                    className="w-full rounded-lg border border-[var(--border)] bg-[var(--background)] px-3 py-1.5 text-sm text-[var(--foreground)] outline-none focus:border-[var(--primary)] disabled:opacity-50"
                  >
                    {GRADE_OPTIONS.map((option) => (
                      <option key={option} value={option}>
                        {option || t("Select...")}
                      </option>
                    ))}
                  </select>
                </label>

                <label className="block">
                  <span className="mb-1 block text-xs font-medium uppercase tracking-wider text-[var(--muted-foreground)]">
                    {t("Date of birth")}
                  </span>
                  <input
                    type="date"
                    value={birthDate}
                    max={new Date().toISOString().slice(0, 10)}
                    onChange={(e) => {
                      setBirthDate(e.target.value);
                      setFieldsSaved(false);
                    }}
                    disabled={savingFields}
                    className="w-full rounded-lg border border-[var(--border)] bg-[var(--background)] px-3 py-1.5 text-sm text-[var(--foreground)] outline-none focus:border-[var(--primary)] disabled:opacity-50"
                  />
                </label>

                <label className="block sm:col-span-2">
                  <span className="mb-1 block text-xs font-medium uppercase tracking-wider text-[var(--muted-foreground)]">
                    {t("Bio")}
                  </span>
                  <textarea
                    value={bio}
                    onChange={(e) => {
                      setBio(e.target.value);
                      setFieldsSaved(false);
                    }}
                    maxLength={500}
                    rows={3}
                    placeholder={t("Tell us a bit about yourself")}
                    disabled={savingFields}
                    className="w-full resize-none rounded-lg border border-[var(--border)] bg-[var(--background)] px-3 py-1.5 text-sm text-[var(--foreground)] outline-none focus:border-[var(--primary)] disabled:opacity-50"
                  />
                </label>
              </div>

              <div className="mt-4 flex items-center gap-3">
                <button
                  onClick={() => void handleSaveFields()}
                  disabled={savingFields || !fieldsDirty}
                  className="flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-sm
                             border border-[var(--border)] text-[var(--foreground)]
                             hover:bg-[var(--background)]/60 disabled:opacity-50 transition-colors"
                >
                  {savingFields ? t("Saving...") : t("Save changes")}
                </button>
                {fieldsSaved && !fieldsDirty && (
                  <span className="text-sm text-[var(--muted-foreground)]">
                    {t("Saved")}
                  </span>
                )}
              </div>
            </div>

            {/* Avatar card */}
            <div className="mt-4 rounded-2xl border border-[var(--border)] bg-[var(--card)] p-6 shadow-sm">
              <h2 className="text-sm font-semibold text-[var(--foreground)]">
                {t("Avatar")}
              </h2>
              <p className="mt-0.5 text-sm text-[var(--muted-foreground)]">
                {t("Upload a picture or pick an icon")}
              </p>

              <div className="mt-4 flex flex-wrap items-center gap-2.5">
                <input
                  ref={fileInputRef}
                  type="file"
                  accept="image/png,image/jpeg,image/webp"
                  className="hidden"
                  onChange={(event) => {
                    const file = event.target.files?.[0];
                    if (file) void handleUpload(file);
                  }}
                />
                <button
                  onClick={() => fileInputRef.current?.click()}
                  disabled={busy}
                  className="flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-sm
                             border border-[var(--border)] text-[var(--foreground)]
                             hover:bg-[var(--background)]/60 disabled:opacity-50 transition-colors"
                >
                  <ImageUp size={14} />
                  {t("Upload image")}
                </button>
                {hasImage && (
                  <button
                    onClick={() => void handleRemoveImage()}
                    disabled={busy}
                    className="flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-sm
                               border border-[var(--border)] text-[var(--muted-foreground)]
                               hover:text-red-500 disabled:opacity-50 transition-colors"
                  >
                    <Trash2 size={14} />
                    {t("Remove photo")}
                  </button>
                )}
              </div>

              {/* Icon grid */}
              <div className="mt-5">
                <p className="mb-2 text-xs font-medium uppercase tracking-wider text-[var(--muted-foreground)]">
                  {t("Or pick an icon")}
                </p>
                <div className="flex flex-wrap gap-2">
                  {AVATAR_ICON_NAMES.map((name) => {
                    const active = !hasImage && name === selectedIcon;
                    const color = selectedColor ?? fallback.color;
                    return (
                      <button
                        key={name}
                        onClick={() =>
                          void applyMarker(`icon:${name}:${color}`)
                        }
                        disabled={busy}
                        aria-label={name}
                        aria-pressed={active}
                        className={`flex h-10 w-10 items-center justify-center rounded-full text-white transition-all disabled:opacity-50 ${
                          active
                            ? "ring-2 ring-[var(--foreground)] ring-offset-2 ring-offset-[var(--card)]"
                            : "opacity-75 hover:opacity-100"
                        }`}
                        style={{ backgroundColor: AVATAR_COLORS[color] }}
                      >
                        {createElement(AVATAR_ICONS[name], {
                          size: 18,
                          strokeWidth: 1.8,
                        })}
                      </button>
                    );
                  })}
                </div>
                <p className="mb-2 mt-4 text-xs font-medium uppercase tracking-wider text-[var(--muted-foreground)]">
                  {t("Color")}
                </p>
                <div className="flex flex-wrap gap-2">
                  {AVATAR_COLOR_NAMES.map((name) => {
                    const active = !hasImage && name === selectedColor;
                    const icon = selectedIcon ?? fallback.icon;
                    return (
                      <button
                        key={name}
                        onClick={() => void applyMarker(`icon:${icon}:${name}`)}
                        disabled={busy}
                        aria-label={name}
                        aria-pressed={active}
                        className={`h-7 w-7 rounded-full transition-all disabled:opacity-50 ${
                          active
                            ? "ring-2 ring-[var(--foreground)] ring-offset-2 ring-offset-[var(--card)]"
                            : "opacity-75 hover:opacity-100"
                        }`}
                        style={{ backgroundColor: AVATAR_COLORS[name] }}
                      />
                    );
                  })}
                </div>
              </div>
            </div>

            {profile.can_change_password && profile.must_change_password && (
              <div className="mt-4 rounded-lg border border-amber-500/30 bg-amber-500/10 px-4 py-3 text-sm text-amber-700 dark:text-amber-400">
                {t("You are still using the password an administrator gave you. Please set your own below.")}
              </div>
            )}

            {/* Password card */}
            {profile.can_change_password && <div className="mt-4 rounded-2xl border border-[var(--border)] bg-[var(--card)] p-6 shadow-sm">
              <h2 className="text-sm font-semibold text-[var(--foreground)]">
                {t("Password")}
              </h2>
              <p className="mt-0.5 text-sm text-[var(--muted-foreground)]">
                {t("Change your password")}
              </p>

              {passwordError && (
                <div className="mt-4 rounded-lg border border-red-500/30 bg-red-500/10 px-4 py-3 text-sm text-red-600 dark:text-red-400">
                  {passwordError}
                </div>
              )}
              {passwordNotice && (
                <div className="mt-4 rounded-lg border border-emerald-500/30 bg-emerald-500/10 px-4 py-3 text-sm text-emerald-600 dark:text-emerald-400">
                  {passwordNotice}
                </div>
              )}

              <div className="mt-4 grid gap-3 sm:max-w-md">
                <label className="block text-xs text-[var(--muted-foreground)]">
                  {t("Current password")}
                  <input
                    type="password"
                    value={currentPassword}
                    onChange={(e) => setCurrentPassword(e.target.value)}
                    disabled={passwordBusy}
                    autoComplete="current-password"
                    className="mt-1 w-full rounded-lg border border-[var(--border)] bg-transparent px-3 py-2 text-sm text-[var(--foreground)] outline-none focus:border-[var(--ring)]"
                  />
                </label>
                <label className="block text-xs text-[var(--muted-foreground)]">
                  {t("New password")}
                  <input
                    type="password"
                    value={newPassword}
                    onChange={(e) => setNewPassword(e.target.value)}
                    disabled={passwordBusy}
                    autoComplete="new-password"
                    className="mt-1 w-full rounded-lg border border-[var(--border)] bg-transparent px-3 py-2 text-sm text-[var(--foreground)] outline-none focus:border-[var(--ring)]"
                  />
                </label>
                <label className="block text-xs text-[var(--muted-foreground)]">
                  {t("Confirm new password")}
                  <input
                    type="password"
                    value={confirmPassword}
                    onChange={(e) => setConfirmPassword(e.target.value)}
                    disabled={passwordBusy}
                    autoComplete="new-password"
                    className="mt-1 w-full rounded-lg border border-[var(--border)] bg-transparent px-3 py-2 text-sm text-[var(--foreground)] outline-none focus:border-[var(--ring)]"
                  />
                </label>
                <div>
                  <button
                    onClick={() => void handleChangePassword()}
                    disabled={
                      passwordBusy ||
                      !currentPassword ||
                      !newPassword ||
                      !confirmPassword
                    }
                    className="flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-sm
                               border border-[var(--border)] text-[var(--foreground)]
                               hover:bg-[var(--background)]/60 disabled:opacity-50 transition-colors"
                  >
                    <Lock size={14} />
                    {t("Update password")}
                  </button>
                </div>
              </div>
            </div>}

            {/* Sign out card */}
            <div className="mt-4 flex items-center justify-between rounded-2xl border border-[var(--border)] bg-[var(--card)] p-6 shadow-sm">
              <div>
                <h2 className="text-sm font-semibold text-[var(--foreground)]">
                  {t("Sign out")}
                </h2>
                <p className="mt-0.5 text-sm text-[var(--muted-foreground)]">
                  {t("End your session on this device")}
                </p>
              </div>
              <button
                onClick={() => void handleSignOut()}
                className="flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-sm
                           border border-red-500/40 text-red-600 dark:text-red-400
                           hover:bg-red-500/10 transition-colors"
              >
                <LogOut size={14} />
                {t("Sign out")}
              </button>
            </div>
          </>
        )}
    </FeaturePage>
  );
}
