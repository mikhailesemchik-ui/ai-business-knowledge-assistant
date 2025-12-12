/**
 * Document-related types matching backend models
 */

export type DocumentType = "pdf" | "docx" | "txt" | "md";

export interface DocumentMetadata {
  doc_id: string;
  filename: string;
  original_filename: string;
  file_type: string;
  file_size: number;
  upload_date: string;
  chunk_count: number;
  is_indexed: boolean;
  created_at: string;
  updated_at: string;
}

export interface DocumentListItem {
  doc_id: string;
  filename: string;
  file_type: string;
  file_size: number;
  upload_date: string;
  is_indexed: boolean;
}

export interface DocumentUploadResponse {
  doc_id: string;
  filename: string;
  status: string;
  message: string;
}

export interface QuestionRequest {
  question: string;
  doc_ids?: string[];
  top_k?: number;
  temperature?: number;
}

export interface SourceReference {
  doc_id: string;
  doc_name: string;
  chunk_text: string;
  page_number?: number;
  relevance_score: number;
}

export interface AnswerResponse {
  answer: string;
  sources: SourceReference[];
  processing_time: number;
}
