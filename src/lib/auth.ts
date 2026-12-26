/* eslint-disable @typescript-eslint/no-explicit-any */
import GoogleProvider from "next-auth/providers/google";
import GitHubProvider from "next-auth/providers/github";
import { PrismaAdapter } from "@auth/prisma-adapter";
import { prisma } from "./prisma";
import { getUserPermissions } from "./syncPolicy";

export const authOptions = {
  adapter: PrismaAdapter(prisma),
  // 只啟用有設定金鑰的登入方式
  providers: [
    ...(process.env.GOOGLE_CLIENT_ID && process.env.GOOGLE_CLIENT_SECRET
      ? [
          GoogleProvider({
            clientId: process.env.GOOGLE_CLIENT_ID,
            clientSecret: process.env.GOOGLE_CLIENT_SECRET,
          }),
        ]
      : []),
    ...(process.env.GITHUB_CLIENT_ID && process.env.GITHUB_CLIENT_SECRET
      ? [
          GitHubProvider({
            clientId: process.env.GITHUB_CLIENT_ID,
            clientSecret: process.env.GITHUB_CLIENT_SECRET,
          }),
        ]
      : []),
  ],
  callbacks: {
    async session({ session, user }: any) {
      if (session.user) {
        session.user.id = user.id;
        session.user.canSync = getUserPermissions(user.email).canSyncToCloud;

        // 查詢用戶是否已綁定 GitHub
        const githubAccount = await prisma.account.findFirst({
          where: {
            userId: user.id,
            provider: "github",
          },
        });

        session.user.hasGitHub = !!githubAccount;
        session.user.githubUsername = githubAccount?.providerAccountId || null;
      }
      return session;
    },
    // 不以相同 email 自動綁定其他 provider（email 可能未驗證，會造成帳號被接管）。
    // 已登入時呼叫 signIn("github")，NextAuth 會安全地綁定到目前帳號。
    async redirect({ url, baseUrl }: any) {
      // 確保總是重定向到當前應用
      if (url.startsWith("/")) return `${baseUrl}${url}`;
      else if (new URL(url).origin === baseUrl) return url;
      return baseUrl;
    },
  },
  pages: {
    signIn: '/auth/signin',
    error: '/auth/error',
  },
  session: {
    strategy: "database",
    maxAge: 30 * 24 * 60 * 60, // 30 days
  },
  secret: process.env.NEXTAUTH_SECRET,
} as any;