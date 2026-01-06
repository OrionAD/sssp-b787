/**
 * Next.js root layout with screenshot capture integration.
 * 
 * This layout initializes the screenshot client to capture
 * all frontend events automatically.
 */

'use client';

import { useEffect } from 'react';
import { initScreenshotCapture } from '@/lib/screenshot-client';

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  useEffect(() => {
    // Initialize screenshot capture on mount
    const apiUrl = process.env.NEXT_PUBLIC_API_URL || '/api/screenshots';
    initScreenshotCapture(apiUrl);

    // Cleanup on unmount
    return () => {
      // Cleanup handled by screenshot client
    };
  }, []);

  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
