import {
  Activity,
  Archive,
  Boxes,
  CalendarClock,
  Container,
  Database,
  FolderOpen,
  Gauge,
  ScrollText,
  Globe,
  KeyRound,
  House,
  ListChecks,
  Server,
  Settings,
  ShieldCheck,
  SquareTerminal,
  Users,
  UserCog,
  Bell,
  Blocks,
  type LucideIcon,
} from 'lucide-react';

/** Khóa nhãn trong namespace shell: nav.<key>. */
export interface NavItem {
  key: string;
  href: string;
  icon: LucideIcon;
  badge?: number;
  /**
   * Trang con hiện thành thanh tab ngang ở đầu nội dung (bố cục kiểu aaPanel: menu trái phẳng,
   * mỗi mục gom vài trang liên quan). Mục cha sáng khi route thuộc `key` của nó hoặc của con.
   */
  children?: { key: string; href: string }[];
}

export interface NavGroup {
  key: 'main' | 'overview' | 'infra' | 'hosting' | 'security' | 'admin' | 'account';
  items: NavItem[];
}

/**
 * Menu Admin phẳng theo thứ tự kiểu aaPanel (Trang chủ → Website → … → Cài đặt), không tiêu đề nhóm.
 * Các trang ít dùng gom vào `children` (tab ngang) để menu trái gọn. `href` gồm basepath của entry.
 */
export const ADMIN_NAV: NavGroup[] = [
  {
    key: 'main',
    items: [
      { key: 'dashboard', href: '/admin/dashboard', icon: House },
      {
        key: 'websites',
        href: '/admin/websites',
        icon: Globe,
        children: [
          { key: 'websites', href: '/admin/websites' },
          { key: 'ssl', href: '/admin/ssl' },
          { key: 'dns', href: '/admin/dns' },
          { key: 'gitDeployments', href: '/admin/git-deployments' },
          { key: 'imports', href: '/admin/imports' },
        ],
      },
      { key: 'wordpress', href: '/admin/wordpress', icon: Blocks },
      { key: 'databases', href: '/admin/databases', icon: Database },
      {
        key: 'docker',
        href: '/admin/compose-projects',
        icon: Container,
        children: [
          { key: 'docker', href: '/admin/compose-projects' },
          { key: 'registries', href: '/admin/docker/registries' },
        ],
      },
      {
        key: 'hosting',
        href: '/admin/hosting-accounts',
        icon: Boxes,
        children: [
          { key: 'accounts', href: '/admin/hosting-accounts' },
          { key: 'packages', href: '/admin/hosting-packages' },
        ],
      },
      { key: 'servers', href: '/admin/servers', icon: Server, badge: 3 },
      { key: 'monitoring', href: '/admin/monitoring', icon: Activity },
      { key: 'security', href: '/admin/security', icon: ShieldCheck },
      {
        key: 'files',
        href: '/admin/files',
        icon: FolderOpen,
        children: [
          { key: 'files', href: '/admin/files' },
          { key: 'sftp', href: '/admin/sftp' },
        ],
      },
      {
        key: 'logs',
        href: '/admin/audit-logs',
        icon: ScrollText,
        children: [
          { key: 'audit', href: '/admin/audit-logs' },
          { key: 'notifications', href: '/admin/notifications' },
        ],
      },
      { key: 'jobs', href: '/admin/jobs', icon: ListChecks },
      {
        key: 'users',
        href: '/admin/users',
        icon: Users,
        children: [
          { key: 'users', href: '/admin/users' },
          { key: 'roles', href: '/admin/roles' },
        ],
      },
      { key: 'cron', href: '/admin/cron', icon: CalendarClock },
      {
        key: 'backups',
        href: '/admin/backups',
        icon: Archive,
        children: [
          { key: 'backups', href: '/admin/backups' },
          { key: 'restores', href: '/admin/restores' },
        ],
      },
      {
        key: 'settings',
        href: '/admin/settings',
        icon: Settings,
        children: [
          { key: 'settings', href: '/admin/settings' },
          { key: 'system', href: '/admin/system/readiness' },
        ],
      },
    ],
  },
];

/** Mục menu đang sáng cho một khóa route (khóa của mục hoặc của một trang con). */
export function findNavItem(groups: NavGroup[], key: string): NavItem | undefined {
  for (const g of groups) {
    for (const it of g.items) {
      if (it.key === key || it.children?.some((c) => c.key === key)) return it;
    }
  }
  return undefined;
}

/** Theo sitemap mục B: chỉ chức năng của USER (không server, gói, user, firewall, Docker). */
export const PORTAL_NAV: NavGroup[] = [
  {
    key: 'overview',
    items: [
      { key: 'overview', href: '/portal/', icon: Gauge },
      { key: 'websites', href: '/portal/websites', icon: Globe },
      { key: 'databases', href: '/portal/databases', icon: Database },
      { key: 'files', href: '/portal/files', icon: FolderOpen },
      { key: 'sftp', href: '/portal/sftp', icon: KeyRound },
      { key: 'cron', href: '/portal/cron', icon: CalendarClock },
      { key: 'backups', href: '/portal/backups', icon: Archive },
      { key: 'wordpress', href: '/portal/wordpress', icon: Blocks },
      { key: 'terminal', href: '/portal/terminal', icon: SquareTerminal },
      { key: 'security', href: '/portal/security', icon: ShieldCheck },
      { key: 'monitoring', href: '/portal/monitoring', icon: Activity },
    ],
  },
  {
    key: 'account',
    items: [
      { key: 'notifications', href: '/portal/notifications', icon: Bell },
      { key: 'profile', href: '/portal/profile', icon: UserCog },
    ],
  },
];
