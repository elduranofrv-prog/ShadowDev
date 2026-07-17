/**
 * Format a Unix timestamp (milliseconds) into a human-readable local time string.
 * Defaults to Africa/Nairobi timezone.
 */

const DEFAULT_TIMEZONE = 'Africa/Nairobi';

/**
 * Format a timestamp for display in chat.
 * Shows time only for today's messages, date + time for older ones.
 *
 * @param {number} timestamp - Unix timestamp in milliseconds.
 * @param {string} [timezone] - IANA timezone string. Defaults to Africa/Nairobi.
 * @returns {string} Formatted time string.
 */
export function formatMessageTime(timestamp, timezone = DEFAULT_TIMEZONE) {
  if (!timestamp) return '';

  const date = new Date(timestamp);
  const now = new Date();

  // Check if message is from today
  const todayInTz = new Date(now.toLocaleString('en-US', { timeZone: timezone }));
  const msgInTz = new Date(date.toLocaleString('en-US', { timeZone: timezone }));

  const isToday =
    todayInTz.getFullYear() === msgInTz.getFullYear() &&
    todayInTz.getMonth() === msgInTz.getMonth() &&
    todayInTz.getDate() === msgInTz.getDate();

  if (isToday) {
    return date.toLocaleTimeString('en-KE', {
      hour: '2-digit',
      minute: '2-digit',
      hour12: true,
      timeZone: timezone,
    });
  }

  return date.toLocaleString('en-KE', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
    hour12: true,
    timeZone: timezone,
  });
}

/**
 * Get relative time description (e.g. "2 minutes ago").
 *
 * @param {number} timestamp - Unix timestamp in milliseconds.
 * @returns {string} Relative time string.
 */
export function timeAgo(timestamp) {
  const seconds = Math.floor((Date.now() - timestamp) / 1000);

  if (seconds < 10) return 'just now';
  if (seconds < 60) return `${seconds}s ago`;
  if (seconds < 3600) return `${Math.floor(seconds / 60)}m ago`;
  if (seconds < 86400) return `${Math.floor(seconds / 3600)}h ago`;
  return `${Math.floor(seconds / 86400)}d ago`;
}
