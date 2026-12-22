# MoodKoi

**A voice assistant that knows when to joke, when to listen, and what to keep private.**

MoodKoi is an early prototype exploring how an AI assistant can adapt to the way people speak. The first assistant, **WALTER**, is designed for work sessions, from planning the next task to debugging a stubborn test.

The first release focuses on English conversations on a single laptop. The assistant's name is customizable.

## One sentence, three ways to help

Imagine saying *“My test failed again.”* What would you want to hear?

| Conversation style | Example response |
| --- | --- |
| Professional | “Which assertion failed? Let's compare the expected and actual values.” |
| Playful | “At least the bug is reliable. What did the test expect?” |
| Supportive | “Let's take one failure at a time. Want a hint or a walkthrough?” |

These examples illustrate the intended experience. Adaptive responses are still in development.

## Try the current prototype

Once the local demo is running, use fictional notes to explore how sharing works.

1. Start as a guest and select **Introduce yourself** to meet the assistant.
2. Select **Private note?** to see how WALTER handles a restricted request.
3. In **Owner controls**, use the code shown in the terminal to save a sample project note.
4. Choose **Share project note · 5 min**. Anyone using that tab can read the shared project note during the grant.
5. Select **Revoke & clear** and repeat the request to check that access has ended.

Rules mode supports offline text interaction. The microphone and read-aloud controls use browser speech services, which may send audio or text to an external provider.

> **Demo safety**\
> Use sample data only. Keep the terminal code off shared screens. The prototype does not verify speakers by voice.

## What we're building next

- **Voice cues** — Combine spoken words with signals such as pace and pauses. Ask for clarification when the signals are ambiguous.
- **Adaptive humor** — Let users choose how playful WALTER can be and ask for a more serious tone at any time.
- **Memory with consent** — Ask before remembering a personal event or scheduling a follow-up. Let users review, correct, and delete memories.
- **Local voice processing** — Support spoken conversations without relying on external speech services.
- **Clear privacy controls** — Show which information WALTER can access and where a request is processed.

## How should WALTER handle a wrong guess?

> **WALTER** — You sound a little frustrated. Want to take a break?\
> **You** — I'm just concentrating.\
> **WALTER** — Got it. I'll keep the next step short.

A person's own explanation should take priority over any prediction. Voice cues can guide a question. They should never grant access to private information.

## Development

The current milestone is a complete conversation on one laptop. Mobile controls, connected devices, additional assistants, and Vietnamese language support are longer-term ideas.

With the project environment activated, run the test suite from the repository root.

```sh
python -m unittest -v
```

## Feedback

If a response feels out of place, share the prompt, the response, and what would have helped instead. Please use fictional examples and leave out personal recordings, private notes, and access codes.
