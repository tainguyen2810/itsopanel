import {
  HardDrive,
  LogOut,
  PanelLeftClose,
  PanelLeftOpen,
  Search,
  ShieldCheck,
} from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { cn } from '@/shared/lib/utils';
import { AppLink } from '@/ui/AppLink';
import { ProgressBar } from '@/ui/ProgressBar';
import { findNavItem, type NavGroup } from './nav';

export interface StorageInfo {
  used: string;
  total: string;
  ratio: number;
}

interface Props {
  groups: NavGroup[];
  activeKey: string;
  collapsed?: boolean;
  areaLabel: string;
  storage?: StorageInfo;
  onNavigate?: () => void;
  onOpenSearch?: () => void;
  onSignOut?: () => void;
  onToggleCollapse?: () => void;
}

export function Brand({ collapsed, areaLabel }: { collapsed?: boolean; areaLabel: string }) {
  const { t } = useTranslation('shell');
  return (
    <div
      className={cn(
        'flex h-12 shrink-0 items-center gap-2 px-4',
        collapsed && 'justify-center px-0',
      )}
    >
      <span className="grid size-7 shrink-0 place-items-center rounded-md bg-primary text-primary-fg">
        <ShieldCheck aria-hidden className="size-4" />
      </span>
      {!collapsed && (
        <span className="min-w-0 leading-tight">
          <span className="block text-sm font-semibold">{t('brand')}</span>
          <span className="block truncate text-xs text-muted">{areaLabel}</span>
        </span>
      )}
    </div>
  );
}

const rowCls =
  'flex w-full items-center gap-2.5 rounded-md px-3 py-1.5 text-sm text-fg/80 hover:bg-surface-hover hover:text-fg focus-visible:outline-2 focus-visible:outline-offset-[-2px] focus-visible:outline-ring';

/**
 * Nội dung sidebar (sidebar cố định và drawer mobile). Bố cục kiểu aaPanel: ô tìm kiếm ở đầu,
 * danh sách phẳng gọn, Đăng xuất và nút thu gọn ở cuối.
 */
export function SidebarNav({
  groups,
  activeKey,
  collapsed = false,
  storage,
  onNavigate,
  onOpenSearch,
  onSignOut,
  onToggleCollapse,
}: Omit<Props, 'areaLabel'>) {
  const { t } = useTranslation('shell');
  const current = findNavItem(groups, activeKey);
  return (
    <>
      {onOpenSearch && (
        <div className={cn('px-3 pb-2', collapsed && 'px-2')}>
          <button
            type="button"
            onClick={onOpenSearch}
            aria-label={collapsed ? t('topbar.search') : undefined}
            className={cn(
              'flex h-8 w-full cursor-pointer items-center gap-2 rounded-md border border-border bg-surface px-2.5 text-sm text-muted hover:border-border-strong focus-visible:outline-2 focus-visible:outline-ring',
              collapsed && 'justify-center px-0',
            )}
          >
            <Search aria-hidden className="size-3.5 shrink-0" />
            {!collapsed && (
              <>
                <span className="truncate">{t('topbar.searchShort')}</span>
                <span className="ml-auto text-xs text-subtle">{t('topbar.searchShortcut')}</span>
                <span className="sr-only">{t('topbar.search')}</span>
              </>
            )}
          </button>
        </div>
      )}
      <nav aria-label={t('nav.label')} className="flex-1 overflow-y-auto px-2 pb-3">
        {groups.map((g) => (
          <div key={g.key} className={cn(g.key !== 'main' && 'mb-3')}>
            {!collapsed && g.key !== 'main' && (
              <p className="px-3 pb-1 text-xs font-medium tracking-wide text-subtle uppercase">
                {t(`nav.groups.${g.key}`)}
              </p>
            )}
            <ul className="flex flex-col gap-0.5">
              {g.items.map((it) => {
                const active = it === current;
                const label = t(`nav.${it.key}` as 'nav.dashboard');
                return (
                  <li key={it.key}>
                    <AppLink
                      href={it.href}
                      onClick={onNavigate}
                      aria-current={active ? 'page' : undefined}
                      title={collapsed ? label : undefined}
                      className={cn(
                        rowCls,
                        active &&
                          'bg-primary-soft font-medium text-primary-text hover:bg-primary-soft hover:text-primary-text',
                        collapsed && 'justify-center px-0 py-2',
                      )}
                    >
                      <it.icon aria-hidden className="size-4 shrink-0" />
                      {collapsed ? (
                        <span className="sr-only">{label}</span>
                      ) : (
                        <>
                          <span className="min-w-0 flex-1 truncate">{label}</span>
                          {it.badge !== undefined && (
                            <span className="rounded-full bg-surface-2 px-1.5 text-xs text-muted tabular-nums">
                              {it.badge}
                            </span>
                          )}
                        </>
                      )}
                    </AppLink>
                  </li>
                );
              })}
            </ul>
          </div>
        ))}
        {onSignOut && (
          <button
            type="button"
            onClick={onSignOut}
            title={collapsed ? t('topbar.signOut') : undefined}
            className={cn(rowCls, 'mt-0.5 cursor-pointer', collapsed && 'justify-center px-0 py-2')}
          >
            <LogOut aria-hidden className="size-4 shrink-0" />
            <span className={cn(collapsed && 'sr-only')}>{t('topbar.signOut')}</span>
          </button>
        )}
      </nav>
      {storage && !collapsed && (
        <div className="m-3 rounded-lg border border-border bg-surface p-3">
          <p className="mb-2 flex items-center gap-2 text-sm font-medium">
            <HardDrive aria-hidden className="size-4 text-muted" />
            {t('storage.title')}
          </p>
          <ProgressBar
            label={t('storage.title')}
            value={storage.ratio * 100}
            thresholds={{ warn: 75, danger: 90 }}
          />
          <p className="mt-1.5 text-xs text-muted tabular-nums">
            {t('storage.used', { used: storage.used, total: storage.total })}
          </p>
        </div>
      )}
      {onToggleCollapse && (
        <div className={cn('flex shrink-0 px-3 py-2', collapsed && 'justify-center px-0')}>
          <button
            type="button"
            onClick={onToggleCollapse}
            aria-label={collapsed ? t('topbar.expand') : t('topbar.collapse')}
            aria-pressed={collapsed}
            className="grid size-8 cursor-pointer place-items-center rounded-md text-muted hover:bg-surface-hover hover:text-fg focus-visible:outline-2 focus-visible:outline-ring"
          >
            {collapsed ? (
              <PanelLeftOpen aria-hidden className="size-4" />
            ) : (
              <PanelLeftClose aria-hidden className="size-4" />
            )}
          </button>
        </div>
      )}
    </>
  );
}

export function Sidebar(props: Props) {
  return (
    <aside
      className={cn(
        'sticky top-0 z-(--z-sidebar) hidden h-dvh shrink-0 flex-col border-r border-border bg-sidebar transition-[width] duration-200 lg:flex',
        props.collapsed ? 'w-16' : 'w-52',
      )}
    >
      <Brand
        areaLabel={props.areaLabel}
        {...(props.collapsed !== undefined ? { collapsed: props.collapsed } : {})}
      />
      <SidebarNav {...props} />
    </aside>
  );
}

/** Thanh tab ngang cho các trang con của mục menu đang mở (như tab "PHP Project | Node.js…" của aaPanel). */
export function SectionTabs({ groups, activeKey }: { groups: NavGroup[]; activeKey: string }) {
  const { t } = useTranslation('shell');
  const item = findNavItem(groups, activeKey);
  const tabs = item?.children ?? [];
  if (!item || tabs.length < 2) return null;
  return (
    <nav
      aria-label={t('nav.section', { name: t(`nav.${item.key}` as 'nav.dashboard') })}
      className="mb-4 flex gap-1 overflow-x-auto rounded-lg border border-border bg-surface p-1"
    >
      {tabs.map((c) => {
        const on = c.key === activeKey;
        return (
          <AppLink
            key={c.key}
            href={c.href}
            aria-current={on ? 'page' : undefined}
            className={cn(
              'shrink-0 rounded-md px-3 py-1.5 text-sm whitespace-nowrap text-muted hover:bg-surface-hover hover:text-fg focus-visible:outline-2 focus-visible:outline-ring',
              on && 'bg-primary-soft font-medium text-primary-text hover:bg-primary-soft',
            )}
          >
            {t(`nav.${c.key}` as 'nav.dashboard')}
          </AppLink>
        );
      })}
    </nav>
  );
}
