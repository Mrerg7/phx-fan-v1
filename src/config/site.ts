export const SITE = {
  name: 'phx.fan',
  title: 'PHX.Fan | Premium Phoenix Sports Domain for Sale | The Ultimate Fan Hub',
  description:
    'PHX.Fan — The premium .fan domain for Phoenix sports fans. Own the ultimate brand for the Southwest’s most passionate sports community, Spring Training capital, and multi-league fan hub. Now available.',
  url: 'https://phx.fan',
  email: 'sales@desertrich.com',
  locale: 'en_US',
  location: 'Phoenix, Arizona',
  publishedDate: '2026-07-02',
} as const;

export const CF_IMAGES = {
  accountHash: '-sPAUAWeA405NiWJ0SNIQA',
  heroImageId: 'fa4aff4a-74a5-4aaf-0d98-893b30367000',
} as const;

export function cfImageUrl(imageId: string, variant = 'public'): string {
  return `https://imagedelivery.net/${CF_IMAGES.accountHash}/${imageId}/${variant}`;
}

export const OG_IMAGE = cfImageUrl(CF_IMAGES.heroImageId);

export const ACQUISITION_MAILTO = `mailto:${SITE.email}?subject=${encodeURIComponent('phx.fan Domain Acquisition Inquiry')}&body=${encodeURIComponent('Hello,\n\nI am interested in acquiring phx.fan.\n\nIntended use:\nBudget range:\n\nThank you.')}`;
