using System;

namespace CountryCards.Client
{
    [Serializable]
    public class MemeOriginDto
    {
        public string summary;
        public string evidence_status;
    }

    [Serializable]
    public class CardDefinitionDto
    {
        public string id;
        public string name;
        public string cardClass;
        public string type; // minion | spell | weapon
        public int cost;
        public int attack;
        public int health;
        public int durability;
        public string rarity;
        public string set;
        public string tribe;
        public string[] keywords;
        public string[] roles;
        public string text;
        public string flavor;
        public bool collectible = true;
        public bool token = false;
        public string hs2014_analogue;
        public MemeOriginDto meme_origin;
    }

    [Serializable]
    public class CardCatalogDto
    {
        public string ruleset_id;
        public int count;
        public CardDefinitionDto[] cards;
    }

    [Serializable]
    public class HeroPowerDto
    {
        public string id;
        public string name;
        public int cost;
        public string text;
    }

    [Serializable]
    public class ClassDefinitionDto
    {
        public string id;
        public string name;
        public string hero_name;
        public string hero_alt;
        public bool playable = true;
        public HeroPowerDto hero_power;
    }

    [Serializable]
    public class ClassCatalogDto
    {
        public string ruleset_id;
        public ClassDefinitionDto[] classes;
    }

    [Serializable]
    public class DeckEntryDto
    {
        public string id;
        public int copies;
    }

    [Serializable]
    public class DeckSideDto
    {
        public string classId;
        public string hero;
        public string hero_power;
        public DeckEntryDto[] cards;
    }

    [Serializable]
    public class MatchupDecksDto
    {
        public string ruleset_id;
        public string matchup;
        public DeckSideDto us_deck;
        public DeckSideDto ru_deck;
    }

    [Serializable]
    public class UiCardParamsDto
    {
        public float disabledAlpha;
        public float hoverHeight;
        public bool hoverRotation;
        public float hoverScale;
        public float hoverSpeed;
        public float height;
        public float spacing;
        public float bentAngle;
        public float rotationSpeed;
        public float rotationSpeedP2;
        public float movementSpeed;
        public float scaleSpeed;
        public float startSizeWhenDraw;
        public float discardedSize;
    }
}
