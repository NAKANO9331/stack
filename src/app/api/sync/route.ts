import { NextRequest, NextResponse } from "next/server";
import { getServerSession } from "next-auth/next";
import { Prisma } from "@prisma/client";
import type { Session } from "next-auth";
import { authOptions } from "@/lib/auth";
import { prisma } from "@/lib/prisma";
import { fingerprint } from "@/lib/progress";
import { getUserPermissions } from "@/lib/syncPolicy";
import { topics as knownTopics } from "@/data/topics";
import { TopicProgress } from "@/types";

const DATA_VERSION = "3.1.0";

interface IncomingTopic {
  data: TopicProgress;
  /** client 上次看到的雲端版本；null 表示 client 認為雲端沒有資料 */
  baseUpdatedAt: string | null;
}

function isProblemList(value: unknown): boolean {
  return Array.isArray(value) && value.every((p) => p && typeof p === "object" && "id" in p);
}

function isIncomingTopic(value: unknown): value is IncomingTopic {
  const v = value as IncomingTopic | null;
  const d = v?.data;
  return (
    !!d &&
    knownTopics.some((t) => t.id === d.topicId) &&
    isProblemList(d.problems) &&
    Array.isArray(d.chapters) &&
    d.chapters.every(
      (c) =>
        Array.isArray(c?.subsections) && c.subsections.every((s) => isProblemList(s?.problems))
    ) &&
    (v.baseUpdatedAt === null ||
      (typeof v.baseUpdatedAt === "string" && !Number.isNaN(Date.parse(v.baseUpdatedAt))))
  );
}

async function getUser() {
  const session = (await getServerSession(authOptions)) as Session | null;
  return session?.user?.id ? session.user : null;
}

const unauthorized = () => NextResponse.json({ error: "Unauthorized" }, { status: 401 });
const forbidden = () =>
  NextResponse.json(
    { error: "Cloud sync is only available for certificate users and admin" },
    { status: 403 }
  );

// GET: 獲取用戶的雲端進度
export async function GET() {
  try {
    const user = await getUser();
    if (!user) return unauthorized();
    if (!getUserPermissions(user.email).canReadFromCloud) return forbidden();

    const rows = await prisma.userProgress.findMany({ where: { userId: user.id } });
    return NextResponse.json({
      progress: rows.map((p) => ({
        topicId: p.topicId,
        data: p.progressData,
        updatedAt: p.updatedAt.toISOString(),
      })),
    });
  } catch (error) {
    console.error("Sync GET error:", error);
    return NextResponse.json({ error: "Failed to fetch progress" }, { status: 500 });
  }
}

/**
 * 樂觀鎖寫入：只有雲端版本仍等於 client 上次看到的版本時才寫入，
 * 否則回報衝突，不會默默覆蓋其他裝置的進度。
 */
async function saveTopic(userId: string, { data, baseUpdatedAt }: IncomingTopic) {
  const topicId = String(data.topicId);
  const now = new Date();
  const values = {
    progressData: data as unknown as Prisma.InputJsonValue,
    version: DATA_VERSION,
    lastSyncAt: now,
    updatedAt: now,
  };

  const { count } = baseUpdatedAt
    ? await prisma.userProgress.updateMany({
        where: { userId, topicId, updatedAt: new Date(baseUpdatedAt) },
        data: values,
      })
    : await prisma.userProgress.createMany({
        data: [{ userId, topicId, ...values }],
        skipDuplicates: true,
      });
  if (count === 1) {
    return { topicId: data.topicId, status: "success", updatedAt: now.toISOString() };
  }

  const existing = await prisma.userProgress.findUnique({
    where: { userId_topicId: { userId, topicId } },
  });
  if (!existing) {
    return { topicId: data.topicId, status: "conflict" };
  }
  const updatedAt = existing.updatedAt.toISOString();
  const cloudData = existing.progressData as unknown as TopicProgress;
  if (fingerprint(cloudData) === fingerprint(data)) {
    return { topicId: data.topicId, status: "success", updatedAt };
  }
  return { topicId: data.topicId, status: "conflict", updatedAt, cloudData };
}

// POST: 同步本地進度到雲端
export async function POST(req: NextRequest) {
  try {
    const user = await getUser();
    if (!user) return unauthorized();
    if (!getUserPermissions(user.email).canSyncToCloud) return forbidden();

    const body = await req.json().catch(() => null);
    const topics: unknown = body?.topics;
    if (
      !Array.isArray(topics) ||
      topics.length > knownTopics.length ||
      !topics.every(isIncomingTopic)
    ) {
      return NextResponse.json({ error: "Invalid progress data" }, { status: 400 });
    }

    const results = await Promise.all(
      topics.map(async (topic) => {
        try {
          return await saveTopic(user.id, topic);
        } catch (error) {
          console.error(`Error syncing topic ${topic.data.topicId}:`, error);
          return { topicId: topic.data.topicId, status: "error" };
        }
      })
    );
    return NextResponse.json({ results });
  } catch (error) {
    console.error("Sync POST error:", error);
    return NextResponse.json({ error: "Failed to sync progress" }, { status: 500 });
  }
}

// DELETE: 刪除用戶的雲端進度（可選）
export async function DELETE(req: NextRequest) {
  try {
    const user = await getUser();
    if (!user) return unauthorized();

    const topicId = new URL(req.url).searchParams.get("topicId");
    await prisma.userProgress.deleteMany({
      where: { userId: user.id, ...(topicId ? { topicId } : {}) },
    });
    return NextResponse.json({ success: true });
  } catch (error) {
    console.error("Sync DELETE error:", error);
    return NextResponse.json({ error: "Failed to delete progress" }, { status: 500 });
  }
}
