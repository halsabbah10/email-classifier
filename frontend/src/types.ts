export type EmailListItem = {
  id: number;
  sender?: string | null;
  subject: string;
  received_at?: string | null;
  created_at: string;
  latest_label?: string | null;
  latest_confidence?: number | null;
};

export type PaginatedEmails = {
  total: number;
  page: number;
  page_size: number;
  items: EmailListItem[];
};

export type EmailOut = {
  id: number;
  sender?: string | null;
  subject: string;
  body: string;
  received_at?: string | null;
  created_at: string;
};

export type ClassificationOut = {
  id: number;
  email_id: number;
  label: string;
  confidence?: number | null;
  method: "ml" | "manual";
  created_at: string;
};

export type EmailDetail = {
  email: EmailOut;
  classifications: ClassificationOut[];
};