using System;
using System.Collections.Generic;
using UnityEngine;

namespace CountryCards.Client
{
    public class CountryCardDatabase : MonoBehaviour
    {
        public CardCatalogDto Catalog { get; private set; }
        public ClassCatalogDto Classes { get; private set; }
        public MatchupDecksDto Matchup { get; private set; }
        public UiCardParamsDto ParametersSnapshot { get; private set; }

        readonly Dictionary<string, CardDefinitionDto> byId = new Dictionary<string, CardDefinitionDto>();
        readonly Dictionary<string, ClassDefinitionDto> classesById = new Dictionary<string, ClassDefinitionDto>();

        public void LoadFromResources()
        {
            var cardsAsset = Resources.Load<TextAsset>("CountryCards/cards");
            var classesAsset = Resources.Load<TextAsset>("CountryCards/classes");
            var decksAsset = Resources.Load<TextAsset>("CountryCards/decks");
            var paramsAsset = Resources.Load<TextAsset>("CountryCards/ui_card_parameters");

            if (cardsAsset == null)
                throw new InvalidOperationException("Missing Resources/CountryCards/cards.json. Run python -m src.export_uicard_data.");

            Catalog = JsonUtility.FromJson<CardCatalogDto>(cardsAsset.text);
            byId.Clear();
            if (Catalog?.cards != null)
                foreach (var c in Catalog.cards)
                    byId[c.id] = c;

            if (classesAsset != null)
            {
                Classes = JsonUtility.FromJson<ClassCatalogDto>(classesAsset.text);
                classesById.Clear();
                if (Classes?.classes != null)
                    foreach (var cls in Classes.classes)
                        classesById[cls.id] = cls;
            }

            if (decksAsset != null)
                Matchup = JsonUtility.FromJson<MatchupDecksDto>(decksAsset.text);

            if (paramsAsset != null)
                ParametersSnapshot = JsonUtility.FromJson<UiCardParamsDto>(paramsAsset.text);
        }

        public CardDefinitionDto GetCard(string id) =>
            byId.TryGetValue(id, out var card) ? card : null;

        public ClassDefinitionDto GetClass(string id) =>
            classesById.TryGetValue(id, out var cls) ? cls : null;

        public List<CardDefinitionDto> ExpandDeck(DeckSideDto side)
        {
            var deck = new List<CardDefinitionDto>();
            if (side?.cards == null)
                return deck;

            foreach (var entry in side.cards)
            {
                var def = GetCard(entry.id);
                if (def == null) continue;
                for (var i = 0; i < entry.copies; i++)
                    deck.Add(def);
            }
            return deck;
        }
    }
}
