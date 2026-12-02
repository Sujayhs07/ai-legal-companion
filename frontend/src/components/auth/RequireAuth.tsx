'use client';

/**
 * Protected-Route Authentication Guard (`RequireAuth`).
 *
 * What: Checks `useAuth()` state and redirects unauthenticated visitors to
 *       `/auth?redirect=<currentPath>` before rendering any protected page content.
 * Why: Prevents Dashboard, Upload, Studio, Risks, Missing Clauses, and Reports from
 *      being viewed or queried without an active user sign-in.
 * Used by: `dashboard`, `upload`, `studio/[id]`, `risks/[id]`, `missing-clauses/[id]`, `reports/[id]`.
 */

import React, { useEffect } from 'react';
import { usePathname, useRouter } from 'next/navigation';
import { useAuth } from '@/lib/auth-context';
import { Scale } from 'lucide-react';

export default function RequireAuth({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();
  const { user, loading } = useAuth();

  useEffect(() => {
    if (!loading && !user) {
      const target = pathname && pathname.startsWith('/') ? pathname : '/dashboard';
      router.replace(`/auth?redirect=${encodeURIComponent(target)}`);
    }
  }, [user, loading, router, pathname]);

  if (loading || !user) {
    return (
      <div className="min-h-[70vh] flex flex-col items-center justify-center space-y-3">
        <Scale className="w-9 h-9 text-[#B77B50] animate-pulse" />
        <p className="text-xs text-[#77766E]">
          {loading ? 'Verifying session...' : 'Redirecting to Sign In...'}
        </p>
      </div>
    );
  }

  return <>{children}</>;
}
