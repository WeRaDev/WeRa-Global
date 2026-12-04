using TMPro;
using Tools.UI.Card;
using UnityEngine;

namespace CountryCards.Client
{
    /// <summary>
    /// Bridges a CountryCards CardDefinitionDto onto an upstream UiCardComponent.
    /// Handles text/stat binding, class tinting, and mana-affordability Disable/Enable gating.
    /// </summary>
    [RequireComponent(typeof(UiCardComponent))]
    public class CountryCardView : MonoBehaviour
    {
        [SerializeField] TMP_Text titleLabel;
        [SerializeField] TMP_Text costLabel;
        [SerializeField] TMP_Text statsLabel;
        [SerializeField] TMP_Text rulesLabel;
        [SerializeField] SpriteRenderer frameRenderer;

        public CardDefinitionDto Definition { get; private set; }
        public UiCardComponent UiCard { get; private set; }
        public bool IsPlayable { get; private set; } = true;

        void Awake()
        {
            UiCard = GetComponent<UiCardComponent>();
        }

        public void Bind(CardDefinitionDto definition)
        {
            Definition = definition;
            gameObject.name = $"{definition.cardClass.ToUpperInvariant()}_{definition.id}";

            if (titleLabel) titleLabel.text = definition.name;
            if (costLabel) costLabel.text = definition.cost.ToString();
            if (rulesLabel) rulesLabel.text = string.IsNullOrEmpty(definition.text) ? definition.flavor : definition.text;

            if (statsLabel)
            {
                statsLabel.text = definition.type == "minion"
                    ? $"{definition.attack}/{definition.health}"
                    : definition.type == "weapon"
                        ? $"{definition.attack}/{definition.durability}"
                        : "SPELL";
            }

            if (frameRenderer)
                frameRenderer.color = ResolveClassColor(definition.cardClass);
        }

        public void RefreshPlayability(int currentMana, int boardCount)
        {
            if (Definition == null || UiCard == null)
                return;

            var boardBlocked = Definition.type == "minion" && boardCount >= 7;
            var affordable = Definition.cost <= currentMana && !boardBlocked;
            if (affordable == IsPlayable)
                return;

            IsPlayable = affordable;
            if (affordable)
                UiCard.Enable();
            else
                UiCard.Disable();
        }

        static Color ResolveClassColor(string classId)
        {
            switch (classId)
            {
                case "us": return new Color(0.92f, 0.78f, 0.34f); // Paladin-gold
                case "ru": return new Color(0.78f, 0.25f, 0.22f); // Warrior-crimson
                case "br": return new Color(0.24f, 0.68f, 0.36f);
                case "jp": return new Color(0.32f, 0.58f, 0.88f);
                default: return new Color(0.56f, 0.58f, 0.62f);   // Global Neutral stone
            }
        }
    }
}
