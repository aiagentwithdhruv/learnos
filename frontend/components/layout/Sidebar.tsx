"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { cn } from "@/lib/utils";
import {
  BookOpen,
  BarChart3,
  Brain,
  GraduationCap,
  Home,
  MessageSquare,
  Route,
  Settings,
  Trophy,
  Users,
} from "lucide-react";

interface NavItem {
  label: string;
  href: string;
  icon: React.ComponentType<{ className?: string }>;
}

const studentNav: NavItem[] = [
  { label: "Dashboard", href: "/dashboard", icon: Home },
  { label: "Courses", href: "/courses", icon: BookOpen },
  { label: "Learning Path", href: "/learning-path", icon: Route },
  { label: "AI Tutor", href: "/tutor", icon: MessageSquare },
  { label: "Assessments", href: "/assessments", icon: GraduationCap },
  { label: "Certificates", href: "/certificates", icon: Trophy },
  { label: "Profile", href: "/profile", icon: Settings },
];

const instructorNav: NavItem[] = [
  { label: "Dashboard", href: "/instructor/dashboard", icon: Home },
  { label: "My Courses", href: "/instructor/courses", icon: BookOpen },
  { label: "Assessments", href: "/instructor/assessments", icon: GraduationCap },
  { label: "Analytics", href: "/instructor/analytics", icon: BarChart3 },
];

const adminNav: NavItem[] = [
  { label: "Dashboard", href: "/admin/dashboard", icon: Home },
  { label: "Users", href: "/admin/users", icon: Users },
  { label: "Courses", href: "/admin/courses", icon: BookOpen },
  { label: "Analytics", href: "/admin/analytics", icon: BarChart3 },
  { label: "Settings", href: "/admin/settings", icon: Settings },
];

interface SidebarProps {
  role?: "student" | "instructor" | "admin";
}

export function Sidebar({ role = "student" }: SidebarProps) {
  const pathname = usePathname();
  const items = role === "admin" ? adminNav : role === "instructor" ? instructorNav : studentNav;

  return (
    <aside className="w-64 bg-surface border-r border-border min-h-screen flex flex-col">
      <div className="p-6 border-b border-border">
        <Link href="/" className="flex items-center gap-2">
          <Brain className="w-7 h-7 text-brand" />
          <span className="text-xl font-bold text-text-primary">LearnOS</span>
        </Link>
      </div>
      <nav className="flex-1 p-4 space-y-1">
        {items.map((item) => {
          const active = pathname === item.href || pathname.startsWith(item.href + "/");
          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                "flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors duration-100",
                active
                  ? "bg-brand/10 text-brand"
                  : "text-text-muted hover:text-text-primary hover:bg-gray-50"
              )}
            >
              <item.icon className="w-5 h-5" />
              {item.label}
            </Link>
          );
        })}
      </nav>
    </aside>
  );
}
