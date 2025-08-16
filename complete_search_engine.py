import numpy as np
import re

class SearchEngine:
    def __init__(self, processed_images):
        self.processed_images = processed_images
        self.tfidf_vectorizer = None
        self.tfidf_matrix = None
        self.sentence_model = None
        self.embeddings = None
        
        # Prepare search indices
        self._build_search_indices()
    
    def _build_search_indices(self):
        """Build search indices for efficient searching"""
        # Extract all content for indexing
        self.documents = []
        self.ocr_texts = []
        self.visual_descriptions = []
        
        for img_data in self.processed_images:
            self.documents.append(img_data['combined_content'])
            self.ocr_texts.append(img_data['ocr_text'])
            self.visual_descriptions.append(img_data['visual_description'])
        
        # Try to build TF-IDF index for keyword matching
        try:
            from sklearn.feature_extraction.text import TfidfVectorizer
            from sklearn.metrics.pairwise import cosine_similarity
            
            self.tfidf_vectorizer = TfidfVectorizer(
                stop_words='english',
                max_features=5000,
                ngram_range=(1, 2),
                lowercase=True
            )
            
            # Fit TF-IDF on all documents
            all_texts = [doc for doc in self.documents if doc.strip()]
            if all_texts:
                self.tfidf_matrix = self.tfidf_vectorizer.fit_transform(all_texts)
            
        except ImportError:
            print("scikit-learn not available - TF-IDF search disabled")
        
        # Try to build semantic embeddings
        try:
            from sentence_transformers import SentenceTransformer
            import torch
            
            # Initialize with explicit CPU device to avoid meta tensor issues
            self.sentence_model = SentenceTransformer('all-MiniLM-L6-v2', device='cpu')
            
            # Encode documents and convert to numpy array to avoid tensor issues
            self.embeddings = self.sentence_model.encode(self.documents, convert_to_tensor=False)
            print(f"Built semantic embeddings for {len(self.documents)} documents")
            
        except Exception as e:
            print(f"sentence-transformers error: {e} - semantic search disabled")
            self.sentence_model = None
            self.embeddings = None
    
    def _calculate_tfidf_similarity(self, query):
        """Calculate TF-IDF based similarity scores"""
        if self.tfidf_matrix is None or self.tfidf_vectorizer is None:
            return np.zeros(len(self.processed_images))
        
        try:
            from sklearn.metrics.pairwise import cosine_similarity
            query_vector = self.tfidf_vectorizer.transform([query])
            similarities = cosine_similarity(query_vector, self.tfidf_matrix).flatten()
            return similarities
        except:
            return np.zeros(len(self.processed_images))
    
    def _calculate_semantic_similarity(self, query):
        """Calculate semantic similarity using sentence embeddings"""
        if self.sentence_model is None or self.embeddings is None:
            return np.zeros(len(self.processed_images))
        
        try:
            from sklearn.metrics.pairwise import cosine_similarity
            query_embedding = self.sentence_model.encode([query])
            similarities = cosine_similarity(query_embedding, self.embeddings).flatten()
            return similarities
        except:
            return np.zeros(len(self.processed_images))
    
    def _calculate_keyword_matches(self, query):
        """Calculate keyword-based matches for specific terms"""
        query_lower = query.lower()
        keyword_scores = []
        
        # Define keyword categories
        color_keywords = ['red', 'blue', 'green', 'yellow', 'orange', 'purple', 'pink', 'black', 'white', 'gray', 'grey']
        ui_keywords = ['button', 'menu', 'form', 'input', 'checkbox', 'dropdown', 'modal', 'popup', 'dialog', 'navigation', 'nav']
        error_keywords = ['error', 'warning', 'alert', 'failed', 'failure', 'exception', 'crash', 'bug']
        
        for i, img_data in enumerate(self.processed_images):
            score = 0
            combined_text = img_data['combined_content'].lower()
            
            # Exact phrase matching
            if query_lower in combined_text:
                score += 1.0
            
            # Keyword category matching
            query_words = query_lower.split()
            for word in query_words:
                if word in combined_text:
                    if word in color_keywords:
                        score += 0.8
                    elif word in ui_keywords:
                        score += 0.7
                    elif word in error_keywords:
                        score += 0.9
                    else:
                        score += 0.5
            
            keyword_scores.append(score)
        
        return np.array(keyword_scores)
    
    def _calculate_simple_text_match(self, query):
        """Simple text matching when advanced libraries aren't available"""
        query_lower = query.lower()
        query_words = set(query_lower.split())
        scores = []
        
        for img_data in self.processed_images:
            content = img_data['combined_content'].lower()
            content_words = set(content.split())
            
            # Calculate overlap
            if query_words:
                overlap = len(query_words.intersection(content_words))
                score = overlap / len(query_words)
            else:
                score = 0
            
            # Boost for exact phrase matches
            if query_lower in content:
                score += 0.5
            
            scores.append(score)
        
        return np.array(scores)
    
    def search(self, query, top_k=5):
        """Search for images matching the query"""
        if not query.strip():
            return []
        
        # Calculate different similarity scores
        tfidf_scores = self._calculate_tfidf_similarity(query)
        semantic_scores = self._calculate_semantic_similarity(query)
        keyword_scores = self._calculate_keyword_matches(query)
        simple_scores = self._calculate_simple_text_match(query)
        
        # Combine scores with weights - fallback to simple matching if advanced methods unavailable
        if np.any(tfidf_scores) or np.any(semantic_scores):
            combined_scores = (
                0.3 * tfidf_scores +
                0.5 * semantic_scores +
                0.2 * keyword_scores
            )
        else:
            # Fallback when advanced libraries aren't available
            combined_scores = (
                0.7 * simple_scores +
                0.3 * keyword_scores
            )
        
        # Get top results
        top_indices = np.argsort(combined_scores)[::-1][:top_k]
        
        results = []
        for idx in top_indices:
            if combined_scores[idx] > 0:  # Only include results with positive scores
                img_data = self.processed_images[idx]
                
                # Determine match type
                match_type = self._determine_match_type(
                    query, 
                    img_data['ocr_text'], 
                    img_data['visual_description']
                )
                
                result = {
                    'file_path': img_data['file_path'],
                    'filename': img_data['filename'],
                    'ocr_text': img_data['ocr_text'],
                    'visual_description': img_data['visual_description'],
                    'confidence': float(combined_scores[idx]),
                    'tfidf_score': float(tfidf_scores[idx]) if np.any(tfidf_scores) else 0.0,
                    'semantic_score': float(semantic_scores[idx]) if np.any(semantic_scores) else 0.0,
                    'keyword_score': float(keyword_scores[idx]),
                    'match_type': match_type,
                    'text_match': self._has_text_match(query, img_data['ocr_text']),
                    'visual_match': self._has_visual_match(query, img_data['visual_description'])
                }
                results.append(result)
        
        return results
    
    def _determine_match_type(self, query, ocr_text, visual_description):
        """Determine if match is primarily text-based, visual-based, or combined"""
        query_lower = query.lower()
        ocr_lower = ocr_text.lower()
        visual_lower = visual_description.lower()
        
        text_match = any(word in ocr_lower for word in query_lower.split())
        visual_match = any(word in visual_lower for word in query_lower.split())
        
        if text_match and visual_match:
            return "Combined (Text + Visual)"
        elif text_match:
            return "Text Content"
        elif visual_match:
            return "Visual Elements"
        else:
            return "Semantic Similarity"
    
    def _has_text_match(self, query, ocr_text):
        """Check if query matches text content"""
        if not ocr_text:
            return False
        
        query_lower = query.lower()
        ocr_lower = ocr_text.lower()
        
        # Check for exact phrase or word matches
        return any(word in ocr_lower for word in query_lower.split() if len(word) > 2)
    
    def _has_visual_match(self, query, visual_description):
        """Check if query matches visual description"""
        if not visual_description:
            return False
        
        query_lower = query.lower()
        visual_lower = visual_description.lower()
        
        # Check for visual-related terms
        visual_terms = ['color', 'button', 'interface', 'screen', 'layout', 'design', 'ui', 'element']
        query_has_visual_terms = any(term in query_lower for term in visual_terms)
        
        if query_has_visual_terms:
            return True
        
        # Check for word matches in visual description
        return any(word in visual_lower for word in query_lower.split() if len(word) > 2)