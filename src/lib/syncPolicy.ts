import "server-only";

/**
 * 雲端同步權限管理（僅限伺服器端，白名單不可進入前端 bundle）
 *
 * 1. Normal User: 只使用 localStorage
 * 2. Certificate User: localStorage + DB 同步
 * 3. Admin: localStorage + DB 同步 + 管理 Certificate User
 */

export type UserRole = "NORMAL" | "CERTIFICATE" | "ADMIN";

export interface UserPermissions {
  role: UserRole;
  canSyncToCloud: boolean;
  canReadFromCloud: boolean;
  canManageCertificates: boolean;
}

// NEXT_PUBLIC_* 只為相容既有部署；請改用 ADMIN_EMAIL / CERTIFICATE_EMAILS
function getAuthorizedEmails() {
  const admin = process.env.ADMIN_EMAIL || process.env.NEXT_PUBLIC_ADMIN_EMAIL || "";
  const certificates = (
    process.env.CERTIFICATE_EMAILS || process.env.NEXT_PUBLIC_CERTIFICATE_EMAILS || ""
  )
    .split(",")
    .map((email) => email.trim())
    .filter(Boolean);
  return { admin, certificates };
}

export function isAdmin(userEmail?: string | null): boolean {
  return !!userEmail && userEmail === getAuthorizedEmails().admin;
}

export function getUserRole(userEmail?: string | null): UserRole {
  if (!userEmail) return "NORMAL";
  if (isAdmin(userEmail)) return "ADMIN";
  return getAuthorizedEmails().certificates.includes(userEmail) ? "CERTIFICATE" : "NORMAL";
}

export function getUserPermissions(userEmail?: string | null): UserPermissions {
  const role = getUserRole(userEmail);
  const canSync = role !== "NORMAL";
  return {
    role,
    canSyncToCloud: canSync,
    canReadFromCloud: canSync,
    canManageCertificates: role === "ADMIN",
  };
}
