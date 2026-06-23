export type Chat = {
  id: string;
  company_name: string | null;
  job_title: string | null;
  status: string;
  notes: string | null;
  created_at: string;
  updated_at: string;
};

export type Message = {
  id: string;
  chat_id: string;
  role: "system" | "assistant" | "user" | string;
  content: string;
  created_at: string;
  updated_at: string;
};

export type ChatCreateInput = {
  company_name?: string | null;
  job_title?: string | null;
  notes?: string | null;
};
