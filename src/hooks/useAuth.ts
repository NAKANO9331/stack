"use client";

import { useSession, signIn, signOut } from "next-auth/react";
import { useCallback } from "react";

export function useAuth() {
  const { data: session, status } = useSession();

  // 登入 - 導向登入頁面讓用戶選擇登入方式
  const login = useCallback(async () => {
    try {
      await signIn(undefined, { callbackUrl: window.location.href });
    } catch (error) {
      console.error("Login error:", error);
    }
  }, []);

  // 登出
  const logout = useCallback(async () => {
    try {
      await signOut({ callbackUrl: "/" });
    } catch (error) {
      console.error("Logout error:", error);
    }
  }, []);

  return {
    user: session?.user,
    isAuthenticated: status === "authenticated",
    isLoading: status === "loading",
    // 僅供 UI 判斷；真正的權限檢查在 API
    canSync: session?.user?.canSync ?? false,
    login,
    logout,
  };
}
