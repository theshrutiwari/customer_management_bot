from ..extensions import mongo_db

def fuzzy_search_faq(query_text):
    # For a real vector search, we could use MongoDB Atlas Vector Search or similar.
    # For this demo, we'll use a basic text index search if a text index exists, 
    # or just a regex search across questions.
    
    faqs_coll = mongo_db["faqs"]
    
    # Try text index search first (requires text index to be set up)
    # db.faqs.createIndex({ question: "text", answer: "text", keywords: "text" })
    try:
        results = list(faqs_coll.find({
            "$text": {"$search": query_text},
            "published": True
        }, {"score": {"$meta": "textScore"}}).sort([("score", {"$meta": "textScore"})]).limit(3))
        
        if results:
             return [{"question": r["question"], "answer": r["answer"], "confidence": r.get("score", 1.0) / 10.0} for r in results]
    except Exception as e:
        # Fallback to simple regex on question if text index fails
        pass

    # Simple fallback: regex
    tokens = query_text.split()
    regex_queries = [{"question": {"$regex": token, "$options": "i"}} for token in tokens if len(token) > 3]
    
    if not regex_queries:
        return []

    results = list(faqs_coll.find({
        "$or": regex_queries,
        "published": True
    }).limit(3))
    
    return [{"question": r["question"], "answer": r["answer"], "confidence": 0.8} for r in results]
