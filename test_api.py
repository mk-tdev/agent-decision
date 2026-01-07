#!/usr/bin/env python
"""
Test script to verify the API is working correctly
"""
import requests
import json


BASE_URL = "http://localhost:8000"


def test_health():
    """Test health endpoint"""
    print("\n=== Testing Health Endpoint ===")
    response = requests.get(f"{BASE_URL}/api/v1/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.status_code == 200


def test_agent_query():
    """Test query that should route to agent workflow"""
    print("\n=== Testing Agent Workflow (Complex Task) ===")
    query_data = {
        "query": "Calculate 15 * 23 + 47 and then explain the result",
        "session_id": "test-session-1"
    }

    response = requests.post(
        f"{BASE_URL}/api/v1/query",
        json=query_data,
        headers={"Content-Type": "application/json"}
    )

    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Route taken: {data['route_taken']}")
        print(f"Reasoning: {data['reasoning']['reasoning']}")
        print(f"Confidence: {data['reasoning']['confidence']}")
        print(f"Response: {data['response']}")
    else:
        print(f"Error: {response.text}")

    return response.status_code == 200


def test_rag_query():
    """Test query that should route to RAG"""
    print("\n=== Testing RAG Q&A (Knowledge Retrieval) ===")
    query_data = {
        "query": "What is LangChain?",
        "session_id": "test-session-2"
    }

    response = requests.post(
        f"{BASE_URL}/api/v1/query",
        json=query_data,
        headers={"Content-Type": "application/json"}
    )

    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Route taken: {data['route_taken']}")
        print(f"Reasoning: {data['reasoning']['reasoning']}")
        print(f"Confidence: {data['reasoning']['confidence']}")
        print(f"Response: {data['response']}")
        if 'sources' in data['execution_details']:
            print(f"Sources: {data['execution_details']['sources']}")
    else:
        print(f"Error: {response.text}")

    return response.status_code == 200


def main():
    """Run all tests"""
    print("Starting API Tests...")
    print(f"Base URL: {BASE_URL}")

    try:
        # Test health
        health_ok = test_health()

        if not health_ok:
            print("\n❌ Health check failed. Make sure the server is running.")
            return

        # Test agent workflow
        agent_ok = test_agent_query()

        # Test RAG
        rag_ok = test_rag_query()

        # Summary
        print("\n=== Test Summary ===")
        print(f"Health Check: {'✅' if health_ok else '❌'}")
        print(f"Agent Workflow: {'✅' if agent_ok else '❌'}")
        print(f"RAG Q&A: {'✅' if rag_ok else '❌'}")

        if health_ok and agent_ok and rag_ok:
            print("\n✅ All tests passed!")
        else:
            print("\n⚠️ Some tests failed")

    except requests.exceptions.ConnectionError:
        print(f"\n❌ Could not connect to {BASE_URL}")
        print("Make sure the server is running with: python run.py")
    except Exception as e:
        print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    main()
