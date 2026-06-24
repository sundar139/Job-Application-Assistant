export type LinkedinQuery = {
  query: string;
  category: string;
  rationale: string;
};

export type NetworkingMessageTemplate = {
  template_type: string;
  subject: string | null;
  body: string;
};

export type FollowUpStep = {
  timing: string;
  action: string;
};

export type NetworkingStrategy = {
  company_name: string;
  job_title: string;
  who_to_search_for: string[];
  search_queries: LinkedinQuery[];
  priority_order: string[];
  message_templates: NetworkingMessageTemplate[];
  follow_up_timeline: FollowUpStep[];
  contact_tracking_checklist: string[];
  warnings: string[];
  chat_id?: string | null;
  generated_at?: string | null;
};

export type ContactStatus =
  | "to_find"
  | "found"
  | "contacted"
  | "replied"
  | "follow_up_due"
  | "closed";

export type ContactPriority = "high" | "medium" | "low";

export type Contact = {
  id: string;
  chat_id: string | null;
  name: string | null;
  company: string;
  role_or_title: string | null;
  source: string;
  priority: ContactPriority;
  status: ContactStatus;
  search_query_used: string | null;
  linkedin_url: string | null;
  email: string | null;
  notes: string | null;
  last_contacted_at: string | null;
  next_follow_up_at: string | null;
  created_at: string | null;
  updated_at: string | null;
};

export type ContactCreate = {
  name?: string | null;
  company: string;
  role_or_title?: string | null;
  source: string;
  priority?: ContactPriority;
  status?: ContactStatus;
  search_query_used?: string | null;
  linkedin_url?: string | null;
  email?: string | null;
  notes?: string | null;
  next_follow_up_at?: string | null;
};

export type ContactUpdate = Partial<Omit<ContactCreate, "company" | "source">> & {
  company?: string;
  source?: string;
  status?: ContactStatus;
  last_contacted_at?: string | null;
};

export const CONTACT_STATUSES: ContactStatus[] = [
  "to_find",
  "found",
  "contacted",
  "replied",
  "follow_up_due",
  "closed",
];
